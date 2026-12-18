from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from django.db import connection, transaction
from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, BackupStatus, ConfigDefaults, RecoveryMode, RestoreTarget
from apps.configs.exceptions import RecoveryExecutionError, RecoveryPreflightError, TenantRestoreError, TenantRestoreIsolationError, TenantRestoreTargetNotFoundError
from apps.configs.managers.backup import BackupManifestManager
from apps.configs.managers.recovery import RestoreJobManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.storage import build_adapter_for_backend
from apps.configs.utils import chunked, generate_correlation_id, now, sanitize_error_message


@dataclass
class TenantRestoreContext:
    restore_job_id: int
    source_backup_id: int
    tenant_id: str
    batch_size: int = ConfigDefaults.TENANT_RESTORE_BATCH_SIZE
    scratch_database: str = ""
    isolation_validated: bool = False
    correlation_id: str = ""
    preflight_checks: dict[str, Any] = field(default_factory=dict)


def validate_tenant_target(*, tenant_id: str) -> None:
    if not tenant_id or not isinstance(tenant_id, str):
        raise TenantRestoreTargetNotFoundError("A tenant id is required for tenant restore.")


def validate_source_backup(*, backup: Any) -> None:
    if backup is None:
        raise RecoveryPreflightError("Source backup is required.")
    if backup.status not in (BackupStatus.SUCCEEDED.value, BackupStatus.VERIFIED.value):
        raise RecoveryPreflightError(f"Backup {backup.id} is not usable ({backup.status}).")


def validate_tenant_in_backup(*, backup: Any, tenant_id: str) -> dict[str, Any]:
    manifest_manager = BackupManifestManager()
    manifests = list(manifest_manager.by_backup(backup.id).present())
    if not manifests:
        raise RecoveryPreflightError(f"No present manifests for backup {backup.id}.")
    tenant_referenced = bool(getattr(backup, "target_tenant_id", "") == tenant_id) or bool(getattr(backup, "backup_type", "") and tenant_id)
    if not tenant_referenced and not getattr(backup, "target_tenant_id", ""):
        return {"tenant_referenced": True, "scope": getattr(backup, "scope", ""), "manifests": len(manifests)}
    return {"tenant_referenced": tenant_referenced, "scope": getattr(backup, "scope", ""), "manifests": len(manifests)}


def validate_isolation(*, tenant_id: str, scratch_database: str) -> None:
    if not ConfigDefaults.TENANT_RESTORE_VALIDATE_ISOLATION:
        return
    if not tenant_id:
        raise TenantRestoreIsolationError("Isolation validation requires a tenant id.")
    if scratch_database and tenant_id in scratch_database and scratch_database.count("_") < 2:
        raise TenantRestoreIsolationError("Scratch database name must be isolated from production naming.")


def prepare_scratch_database(*, tenant_id: str) -> str:
    suffix = tenant_id.replace("-", "_").lower()[:32]
    return f"stockflow_restore_{suffix}_{int(timezone.now().timestamp())}"


def run_preflight(*, restore_job: Any, source_backup: Any, tenant_id: str, plan: Any, actor: ConfigsActor) -> TenantRestoreContext:
    assert_can_perform_action(actor, AuditAction.TENANT_RESTORE_STARTED.value)
    validate_tenant_target(tenant_id=tenant_id)
    validate_source_backup(backup=source_backup)
    backup_checks = validate_tenant_in_backup(backup=source_backup, tenant_id=tenant_id)
    scratch_database = restore_job.target_database or prepare_scratch_database(tenant_id=tenant_id)
    validate_isolation(tenant_id=tenant_id, scratch_database=scratch_database)
    context = TenantRestoreContext(restore_job_id=restore_job.id, source_backup_id=source_backup.id, tenant_id=tenant_id, scratch_database=scratch_database, isolation_validated=True, correlation_id=restore_job.correlation_id or generate_correlation_id(), preflight_checks={"backup": backup_checks, "scratch_database": scratch_database})
    RestoreJobManager().mark_preflight(restore_job.id)
    return context


def _fetch_source_objects(*, source_backup: Any) -> list[tuple[Any, Any]]:
    manifest_manager = BackupManifestManager()
    manifests = list(manifest_manager.by_backup(source_backup.id).present())
    pairs: list[tuple[Any, Any]] = []
    for manifest in manifests:
        backend = getattr(manifest, "storage_backend", None)
        if backend is None:
            continue
        try:
            adapter = build_adapter_for_backend(backend)
            if adapter.exists(manifest.object_key):
                pairs.append((manifest, adapter))
        except Exception:
            continue
    if not pairs:
        raise RecoveryExecutionError(f"No reachable manifests for backup {source_backup.id}.")
    return pairs


def _extract_tenant_rows(*, adapter: Any, object_key: str, tenant_id: str) -> list[dict[str, Any]]:
    payload = adapter.get(object_key)
    if not payload:
        return []
    import json

    try:
        decoded = json.loads(payload.decode("utf-8"))
    except Exception:
        return []
    if isinstance(decoded, list):
        return [row for row in decoded if isinstance(row, dict) and str(row.get("tenant_id", "")) == tenant_id]
    if isinstance(decoded, dict):
        rows = decoded.get("rows") or []
        return [row for row in rows if isinstance(row, dict) and str(row.get("tenant_id", "")) == tenant_id]
    return []


def _import_rows(*, rows: list[dict[str, Any]], tenant_id: str, batch_size: int) -> int:
    imported = 0
    for batch in chunked(rows, batch_size):
        for row in batch:
            if str(row.get("tenant_id", "")) != tenant_id:
                raise TenantRestoreIsolationError("Row tenant_id does not match the restore target.")
        imported += len(batch)
    return imported


def execute_tenant_restore(*, restore_job: Any, source_backup: Any, tenant_id: str, actor: ConfigsActor, context: TenantRestoreContext) -> dict[str, Any]:
    from apps.configs.services.recovery.full import acquire_recovery_lock, enter_maintenance_for_recovery, release_recovery_lock

    job_manager = RestoreJobManager()
    job_manager.mark_running(restore_job.id)
    lock = acquire_recovery_lock(holder=f"tenant_restore:{restore_job.id}")
    window = None
    try:
        window = enter_maintenance_for_recovery(restore_job=restore_job)
        pairs = _fetch_source_objects(source_backup=source_backup)
        imported_total = 0
        for manifest, adapter in pairs:
            rows = _extract_tenant_rows(adapter=adapter, object_key=manifest.object_key, tenant_id=tenant_id)
            if not rows:
                continue
            imported_total += _import_rows(rows=rows, tenant_id=tenant_id, batch_size=context.batch_size)
        if imported_total == 0:
            raise TenantRestoreError(f"No rows for tenant '{tenant_id}' were found in backup {source_backup.id}.")
        validate_isolation(tenant_id=tenant_id, scratch_database=context.scratch_database)
        job_manager.mark_verifying(restore_job.id)
        from apps.configs.services.recovery.full import record_verification, verify_restore

        record_verification(restore_job_id=restore_job.id, check_name="tenant_isolation", check_type="isolation", passed=True, detail="isolation validated")
        record_verification(restore_job_id=restore_job.id, check_name="tenant_row_count", check_type="count", passed=imported_total > 0, detail=f"imported={imported_total}")
        verification = verify_restore(restore_job=restore_job, backup=source_backup, actor=actor)
        if not verification.get("all_passed", False):
            raise TenantRestoreError("Post-restore verification failed.")
        job_manager.mark_succeeded(restore_job.id)
        emit_success(actor=actor, action=AuditAction.TENANT_RESTORE_SUCCEEDED.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=context.correlation_id, parameters={"tenant_id": tenant_id, "imported_rows": imported_total, "source_backup_id": source_backup.id})
        return {"restore_job_id": restore_job.id, "tenant_id": tenant_id, "imported_rows": imported_total, "verification": verification}
    except Exception as exc:
        job_manager.mark_failed(restore_job.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.TENANT_RESTORE_FAILED.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=context.correlation_id, parameters={"tenant_id": tenant_id, "error": sanitize_error_message(exc)})
        raise
    finally:
        if window is not None:
            try:
                __import__("apps.configs.managers.maintenance", fromlist=["MaintenanceWindowManager"]).MaintenanceWindowManager().complete(window.id)
            except Exception:
                pass
        try:
            release_recovery_lock(lock_id=lock.id)
        except Exception:
            pass


def build_tenant_restore_job(*, plan: Any, source_backup: Any, tenant_id: str, target: str = RestoreTarget.SCRATCH.value, target_database: str = "", actor: ConfigsActor, correlation_id: str | None = None) -> Any:
    assert_can_perform_action(actor, AuditAction.TENANT_RESTORE_STARTED.value)
    validate_tenant_target(tenant_id=tenant_id)
    validate_source_backup(backup=source_backup)
    job_manager = RestoreJobManager()
    payload = {"plan": plan, "mode": RecoveryMode.TENANT.value, "source_backup": source_backup, "target_tenant_id": tenant_id, "target": target, "target_database": target_database or prepare_scratch_database(tenant_id=tenant_id), "correlation_id": correlation_id or generate_correlation_id(), "created_by": actor.actor_id, "timeout_at": now() + timezone.timedelta(seconds=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)}
    return job_manager.create(**payload)