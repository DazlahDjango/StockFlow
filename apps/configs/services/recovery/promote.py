from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, RecoveryStatus, RestoreTarget
from apps.configs.exceptions import RecoveryPromotionError, RecoveryVerificationError
from apps.configs.managers.backup import BackupJobManager
from apps.configs.managers.maintenance import MaintenanceWindowManager, PlatformLockManager
from apps.configs.managers.recovery import RestoreJobManager, RestoreVerificationManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.utils import generate_correlation_id, now, sanitize_error_message


def _verification_gates() -> list[tuple[str, str]]:
    return [("storage_accessible", "storage"), ("checksum_verified", "integrity"), ("restore_job_succeeded", "state"), ("tenant_isolation", "isolation")]


def build_verification_report(*, restore_job: Any, backup: Any) -> dict[str, Any]:
    verification_manager = RestoreVerificationManager()
    results = list(verification_manager.by_restore_job(restore_job.id).ordered_by_sequence())
    passed = sum(1 for item in results if item.passed)
    failed = [item.check_name for item in results if not item.passed]
    return {"restore_job_id": restore_job.id, "total": len(results), "passed": passed, "failed": failed, "all_passed": len(results) > 0 and passed == len(results) and not failed}


def verify_after_restore(*, restore_job: Any, backup: Any, actor: ConfigsActor) -> dict[str, Any]:
    from apps.configs.services.recovery.full import record_verification

    if backup is None:
        raise RecoveryVerificationError("Backup is required for post-restore verification.")
    checks: list[dict[str, Any]] = []
    storage_ok = _verify_storage_accessible(backup=backup)
    checks.append({"name": "storage_accessible", "type": "storage", "passed": storage_ok, "detail": "storage check"})
    record_verification(restore_job_id=restore_job.id, check_name="storage_accessible", check_type="storage", passed=storage_ok, detail="storage check")
    integrity_ok = _verify_checksum(backup=backup)
    checks.append({"name": "checksum_verified", "type": "integrity", "passed": integrity_ok, "detail": "checksum check"})
    record_verification(restore_job_id=restore_job.id, check_name="checksum_verified", check_type="integrity", passed=integrity_ok, detail="checksum check")
    state_ok = _verify_restore_state(restore_job=restore_job)
    checks.append({"name": "restore_job_succeeded", "type": "state", "passed": state_ok, "detail": "restore state check"})
    record_verification(restore_job_id=restore_job.id, check_name="restore_job_succeeded", check_type="state", passed=state_ok, detail="restore state check")
    report = {"restore_job_id": restore_job.id, "total": len(checks), "passed": sum(1 for check in checks if check["passed"]), "failed": [check["name"] for check in checks if not check["passed"]], "checks": checks}
    report["all_passed"] = report["passed"] == report["total"] and not report["failed"]
    return report


def _verify_storage_accessible(*, backup: Any) -> bool:
    manifest_manager = __import__("apps.configs.managers.backup", fromlist=["BackupManifestManager"]).BackupManifestManager()
    manifests = list(manifest_manager.by_backup(backup.id).present())
    if not manifests:
        return False
    for manifest in manifests:
        backend = getattr(manifest, "storage_backend", None)
        if backend is None:
            continue
        try:
            adapter = __import__("apps.configs.services.storage", fromlist=["build_adapter_for_backend"]).build_adapter_for_backend(backend)
            if adapter.exists(manifest.object_key):
                return True
        except Exception:
            continue
    return False


def _verify_checksum(*, backup: Any) -> bool:
    manifest_manager = __import__("apps.configs.managers.backup", fromlist=["BackupManifestManager"]).BackupManifestManager()
    manifests = list(manifest_manager.by_backup(backup.id).present())
    if not manifests:
        return False
    for manifest in manifests:
        if not manifest.checksum:
            continue
        backend = getattr(manifest, "storage_backend", None)
        if backend is None:
            continue
        try:
            adapter = __import__("apps.configs.services.storage", fromlist=["build_adapter_for_backend"]).build_adapter_for_backend(backend)
            if adapter.verify_checksum(manifest.object_key, expected_checksum=manifest.checksum):
                return True
        except Exception:
            continue
    return False


def _verify_restore_state(*, restore_job: Any) -> bool:
    return restore_job.status in (RecoveryStatus.VERIFYING.value, RecoveryStatus.SUCCEEDED.value)


def evaluate_promotion_gates(*, restore_job: Any) -> dict[str, Any]:
    if restore_job.target != RestoreTarget.STAGING.value:
        raise RecoveryPromotionError("Only staging restores can be promoted.")
    if restore_job.status != RecoveryStatus.SUCCEEDED.value:
        raise RecoveryPromotionError(f"Restore job {restore_job.id} is not succeeded ({restore_job.status}).")
    if restore_job.promoted_at is not None:
        raise RecoveryPromotionError("Restore job has already been promoted.")
    verification_manager = RestoreVerificationManager()
    report = build_verification_report(restore_job=restore_job, backup=getattr(restore_job, "source_backup", None))
    if not report.get("all_passed", False):
        raise RecoveryPromotionError(f"Verification gates failed: {report.get('failed')}.")
    return report


def acquire_promotion_lock(*, holder: str) -> Any:
    lock_manager = PlatformLockManager()
    lock, acquired = lock_manager.acquire(name="configs:promotion", scope="system", holder=holder, ttl_seconds=ConfigDefaults.MAINTENANCE_LOCK_TTL_SECONDS, defaults={"description": "Promotion lock"})
    if not acquired and lock is not None and lock.holder != holder:
        raise RecoveryPromotionError(f"Promotion lock is held by {lock.holder}.")
    return lock


def release_promotion_lock(*, lock_id: int) -> None:
    PlatformLockManager().release(lock_id)


def enter_production_maintenance(*, restore_job: Any) -> Any:
    window_manager = MaintenanceWindowManager()
    start = now()
    window = window_manager.schedule(scope="system", starts_at=start, ends_at=start + timezone.timedelta(seconds=ConfigDefaults.MAINTENANCE_LOCK_TTL_SECONDS), defaults={"reason": f"promotion:{restore_job.id}", "created_by": restore_job.created_by or "system"})
    window_manager.start(window.id)
    return window


def promote_restore(*, restore_job: Any, actor: ConfigsActor, correlation_id: str | None = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RECOVERY_PROMOTED.value)
    report = evaluate_promotion_gates(restore_job=restore_job)
    job_manager = RestoreJobManager()
    lock = acquire_promotion_lock(holder=f"promotion:{restore_job.id}")
    window = None
    try:
        window = enter_production_maintenance(restore_job=restore_job)
        if restore_job.promoted_at is not None:
            raise RecoveryPromotionError("Restore job has already been promoted.")
        job_manager.mark_promoted(restore_job.id)
        emit_success(actor=actor, action=AuditAction.RECOVERY_PROMOTED.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=correlation_id or restore_job.correlation_id or generate_correlation_id(), parameters={"target": restore_job.target, "verification": report})
        return {"restore_job_id": restore_job.id, "promoted_at": timezone.now().isoformat(), "verification": report}
    except Exception as exc:
        emit_failure(actor=actor, action=AuditAction.RECOVERY_PROMOTED.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=correlation_id or restore_job.correlation_id or generate_correlation_id(), parameters={"target": restore_job.target, "error": sanitize_error_message(exc)})
        raise
    finally:
        if window is not None:
            try:
                MaintenanceWindowManager().complete(window.id)
            except Exception:
                pass
        try:
            release_promotion_lock(lock_id=lock.id)
        except Exception:
            pass


def verify_promotion_safety(*, restore_job: Any) -> bool:
    if restore_job.target != RestoreTarget.STAGING.value:
        return False
    if restore_job.status != RecoveryStatus.SUCCEEDED.value:
        return False
    if restore_job.promoted_at is not None:
        return False
    verification_manager = RestoreVerificationManager()
    report = build_verification_report(restore_job=restore_job, backup=getattr(restore_job, "source_backup", None))
    return bool(report.get("all_passed", False))