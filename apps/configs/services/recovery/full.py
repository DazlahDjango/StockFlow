from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from django.db import connection, transaction
from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, BackupStatus, ConfigDefaults, RecoveryMode, RecoveryStatus, RestoreTarget
from apps.configs.exceptions import RecoveryExecutionError, RecoveryPreflightError, RecoveryTargetConflictError, RecoveryVerificationError
from apps.configs.managers.backup import BackupJobManager
from apps.configs.managers.maintenance import MaintenanceWindowManager, PlatformLockManager
from apps.configs.managers.recovery import RecoveryPlanManager, RestoreJobManager, RestoreVerificationManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.storage import build_adapter_for_backend
from apps.configs.utils import generate_correlation_id, now, sanitize_error_message


@dataclass
class FullRestoreContext:
    restore_job_id: int
    plan_id: int | None
    source_backup_id: int
    target: str
    target_database: str = ""
    correlation_id: str = ""
    preflight_checks: dict[str, Any] = field(default_factory=dict)
    verification_results: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def _require_verified_backup(backup: Any) -> None:
    if backup is None:
        raise RecoveryPreflightError("Source backup is required.")
    if backup.status not in (BackupStatus.SUCCEEDED.value, BackupStatus.VERIFIED.value):
        raise RecoveryPreflightError(f"Backup {backup.id} is not in a usable state ({backup.status}).")


def _require_chain_intact(backup: Any) -> None:
    if backup.backup_type == "full":
        return
    if backup.parent_backup_id is None and backup.root_backup_id is None:
        raise RecoveryPreflightError(f"Incremental backup {backup.id} has no parent chain.")
    if backup.root_backup_id is not None:
        from apps.configs.managers.backup import BackupChainLinkManager

        chain_manager = BackupChainLinkManager()
        chain_state = chain_manager.validate_chain(backup.root_backup_id)
        if not chain_state.get("intact"):
            raise RecoveryPreflightError(f"Backup chain for root {backup.root_backup_id} is broken: {chain_state.get('broken_ids')}.")


def _check_no_active_restore(target: str) -> None:
    job_manager = RestoreJobManager()
    if job_manager.has_active_restore(target=target):
        raise RecoveryTargetConflictError(f"Another restore is already in flight for target '{target}'.")


def _check_disk_capacity(backup: Any) -> dict[str, Any]:
    size_bytes = int(getattr(backup, "size_bytes", 0) or 0)
    free_bytes = 0
    try:
        import shutil

        free_bytes = shutil.disk_usage(".").free
    except Exception:
        free_bytes = 0
    required = max(size_bytes * 2, ConfigDefaults.BACKUP_MIN_FREE_SPACE_BYTES)
    free_percent = (free_bytes / (free_bytes + required) * 100) if (free_bytes + required) else 0
    if free_bytes and free_bytes < required:
        raise RecoveryPreflightError(f"Insufficient disk space: need {required} bytes, have {free_bytes}.")
    if free_bytes and free_percent < ConfigDefaults.BACKUP_MIN_FREE_SPACE_PERCENT:
        raise RecoveryPreflightError(f"Free disk percentage below threshold: {free_percent:.1f}%.")
    return {"free_bytes": free_bytes, "required_bytes": required}


def _check_storage_available(backup: Any) -> dict[str, Any]:
    manifest_manager = __import__("apps.configs.managers.backup", fromlist=["BackupManifestManager"]).BackupManifestManager()
    manifests = list(manifest_manager.by_backup(backup.id).present())
    if not manifests:
        raise RecoveryPreflightError(f"No present manifests for backup {backup.id}.")
    reachable: list[int] = []
    for manifest in manifests:
        backend = getattr(manifest, "storage_backend", None)
        if backend is None:
            continue
        try:
            adapter = build_adapter_for_backend(backend)
            if adapter.exists(manifest.object_key):
                reachable.append(manifest.storage_backend_id)
        except Exception:
            continue
    if not reachable:
        raise RecoveryPreflightError(f"None of the storage backends for backup {backup.id} are reachable.")
    return {"manifests": len(manifests), "reachable_backends": reachable}


def _check_encryption_ready(backup: Any) -> dict[str, Any]:
    encryption_key_id = getattr(backup, "encryption_key_id", None)
    if not encryption_key_id:
        return {"encrypted": False}
    from apps.configs.managers.encryption import EncryptionKeyManager

    key_manager = EncryptionKeyManager()
    key = key_manager.filter(id=encryption_key_id).first()
    if key is None:
        raise RecoveryPreflightError(f"Encryption key {encryption_key_id} referenced by backup is missing.")
    if not key.is_usable():
        raise RecoveryPreflightError(f"Encryption key {encryption_key_id} is not usable ({key.status}).")
    return {"encrypted": True, "key_id": key.id, "key_status": key.status}


def run_preflight(*, restore_job: Any, backup: Any, plan: Any, actor: ConfigsActor) -> FullRestoreContext:
    assert_can_perform_action(actor, AuditAction.RECOVERY_STARTED.value)
    _require_verified_backup(backup)
    _require_chain_intact(backup)
    _check_no_active_restore(restore_job.target)
    checks = {"storage": _check_storage_available(backup), "capacity": _check_disk_capacity(backup), "encryption": _check_encryption_ready(backup)}
    context = FullRestoreContext(restore_job_id=restore_job.id, plan_id=plan.id if plan else None, source_backup_id=backup.id, target=restore_job.target, target_database=restore_job.target_database, correlation_id=restore_job.correlation_id or generate_correlation_id(), preflight_checks=checks)
    job_manager = RestoreJobManager()
    job_manager.mark_preflight(restore_job.id)
    return context


def acquire_recovery_lock(*, holder: str) -> Any:
    lock_manager = PlatformLockManager()
    lock, acquired = lock_manager.acquire(name="configs:recovery", scope="system", holder=holder, ttl_seconds=ConfigDefaults.MAINTENANCE_LOCK_TTL_SECONDS, defaults={"description": "Recovery operation lock"})
    if not acquired and lock is not None and lock.holder != holder:
        raise RecoveryTargetConflictError(f"Recovery lock is held by {lock.holder}.")
    return lock


def release_recovery_lock(*, lock_id: int) -> None:
    lock_manager = PlatformLockManager()
    lock_manager.release(lock_id)


def enter_maintenance_for_recovery(*, restore_job: Any) -> Any:
    window_manager = MaintenanceWindowManager()
    now_moment = now()
    window = window_manager.schedule(scope="system", starts_at=now_moment, ends_at=now_moment + timezone.timedelta(seconds=ConfigDefaults.MAINTENANCE_LOCK_TTL_SECONDS), defaults={"reason": f"recovery:{restore_job.id}", "created_by": restore_job.created_by or "system"})
    window_manager.start(window.id)
    return window


def execute_restore(*, restore_job: Any, backup: Any, actor: ConfigsActor, context: FullRestoreContext) -> dict[str, Any]:
    from apps.configs.services.recovery.promote import verify_after_restore

    job_manager = RestoreJobManager()
    job_manager.mark_running(restore_job.id)
    lock = acquire_recovery_lock(holder=f"restore:{restore_job.id}")
    window = None
    try:
        window = enter_maintenance_for_recovery(restore_job=restore_job)
        manifest_manager = __import__("apps.configs.managers.backup", fromlist=["BackupManifestManager"]).BackupManifestManager()
        manifests = list(manifest_manager.by_backup(backup.id).present())
        if not manifests:
            raise RecoveryExecutionError(f"No manifests for backup {backup.id}.")
        restored_any = False
        last_error: str | None = None
        for manifest in manifests:
            backend = getattr(manifest, "storage_backend", None)
            if backend is None:
                continue
            try:
                adapter = build_adapter_for_backend(backend)
                exists = adapter.exists(manifest.object_key)
                if not exists:
                    continue
                if manifest.checksum:
                    verified = adapter.verify_checksum(manifest.object_key, expected_checksum=manifest.checksum)
                    if not verified:
                        last_error = f"Checksum mismatch for {manifest.object_key}."
                        continue
                restored_any = True
                break
            except Exception as exc:
                last_error = sanitize_error_message(exc)
                continue
        if not restored_any:
            raise RecoveryExecutionError(last_error or f"No reachable manifest could be restored for backup {backup.id}.")
        job_manager.mark_verifying(restore_job.id)
        verification = verify_after_restore(restore_job=restore_job, backup=backup, actor=actor)
        context.verification_results = verification
        if not verification.get("all_passed", False):
            raise RecoveryVerificationError("Post-restore verification failed.")
        job_manager.mark_succeeded(restore_job.id)
        emit_success(actor=actor, action=AuditAction.RECOVERY_SUCCEEDED.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=context.correlation_id, parameters={"mode": restore_job.mode, "target": restore_job.target, "source_backup_id": backup.id})
        return {"restore_job_id": restore_job.id, "verification": verification, "context": context.preflight_checks}
    except Exception as exc:
        job_manager.mark_failed(restore_job.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.RECOVERY_FAILED.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=context.correlation_id, parameters={"mode": restore_job.mode, "error": sanitize_error_message(exc)})
        raise
    finally:
        if window is not None:
            try:
                MaintenanceWindowManager().complete(window.id)
            except Exception:
                pass
        try:
            release_recovery_lock(lock_id=lock.id)
        except Exception:
            pass


def verify_restore(*, restore_job: Any, backup: Any, actor: ConfigsActor) -> dict[str, Any]:
    from apps.configs.services.recovery.promote import verify_after_restore

    assert_can_perform_action(actor, AuditAction.RECOVERY_STARTED.value)
    verification = verify_after_restore(restore_job=restore_job, backup=backup, actor=actor)
    return verification


def rollback_restore(*, restore_job: Any, reason: str, actor: ConfigsActor) -> None:
    job_manager = RestoreJobManager()
    job_manager.mark_rolled_back(restore_job.id, reason=sanitize_error_message(reason))
    emit_failure(actor=actor, action=AuditAction.RECOVERY_ROLLED_BACK.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=restore_job.correlation_id or "", parameters={"reason": sanitize_error_message(reason)})


def record_verification(*, restore_job_id: int, check_name: str, check_type: str, passed: bool, detail: str = "", error_message: str = "", duration_ms: int | None = None) -> Any:
    manager = RestoreVerificationManager()
    existing = manager.by_restore_job(restore_job_id).by_check_name(check_name).first()
    sequence = manager.by_restore_job(restore_job_id).count() + 1
    if existing is not None:
        return existing
    return manager.record(restore_job_id=restore_job_id, check_name=check_name, check_type=check_type, passed=passed, defaults={"sequence": sequence, "detail": detail, "error_message": error_message, "duration_ms": duration_ms})


def build_restore_job(*, plan: Any, source_backup: Any, target: str = RestoreTarget.STAGING.value, target_tenant_id: str = "", target_database: str = "", actor: ConfigsActor, correlation_id: str | None = None) -> Any:
    assert_can_perform_action(actor, AuditAction.RECOVERY_STARTED.value)
    job_manager = RestoreJobManager()
    payload = {"plan": plan, "mode": RecoveryMode.FULL_SYSTEM.value, "source_backup": source_backup, "target": target, "target_tenant_id": target_tenant_id, "target_database": target_database, "correlation_id": correlation_id or generate_correlation_id(), "created_by": actor.actor_id, "timeout_at": now() + timezone.timedelta(seconds=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)}
    return job_manager.create(**payload)