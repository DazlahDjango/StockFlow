from __future__ import annotations

from typing import Any

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, BackupScope, BackupType, ConfigDefaults
from apps.configs.exceptions import BackupExecutionError, BackupNotFoundError
from apps.configs.managers.backup import BackupJobManager, BackupManifestManager
from apps.configs.managers.retention import RetentionPolicyManager
from apps.configs.services.audit import emit_success
from apps.configs.services.backup import cancel_backup, chain_for_restore, create_backup, create_differential_backup, create_full_backup, create_incremental_backup, create_synthetic_backup, prune_backup_chain, prune_expired_backups, retry_failed_backup, validate_chain, verify_backup_checksums, verify_backup_restore
from apps.configs.services.job_service import create_job
from apps.configs.utils import compute_retention_cutoff, now


def run_full_backup(*, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", storage_backend_ids: list[int] | None = None, verify: bool = True) -> dict[str, Any]:
    return create_full_backup(actor=actor, scope=scope, target_tenant_id=target_tenant_id, storage_backend_ids=storage_backend_ids, verify=verify)


def run_incremental_backup(*, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", parent_backup_id: int | None = None, storage_backend_ids: list[int] | None = None, verify: bool = True) -> dict[str, Any]:
    return create_incremental_backup(actor=actor, scope=scope, target_tenant_id=target_tenant_id, parent_backup_id=parent_backup_id, storage_backend_ids=storage_backend_ids, verify=verify)


def run_differential_backup(*, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", parent_backup_id: int | None = None, storage_backend_ids: list[int] | None = None, verify: bool = True) -> dict[str, Any]:
    return create_differential_backup(actor=actor, scope=scope, target_tenant_id=target_tenant_id, parent_backup_id=parent_backup_id, storage_backend_ids=storage_backend_ids, verify=verify)


def run_synthetic_backup(*, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", parent_backup_id: int | None = None, storage_backend_ids: list[int] | None = None, verify: bool = True) -> dict[str, Any]:
    return create_synthetic_backup(actor=actor, scope=scope, target_tenant_id=target_tenant_id, parent_backup_id=parent_backup_id, storage_backend_ids=storage_backend_ids, verify=verify)


def run_backup(*, backup_type: str, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", parent_backup_id: int | None = None, storage_backend_ids: list[int] | None = None, verify: bool = True) -> dict[str, Any]:
    return create_backup(backup_type=backup_type, scope=scope, target_tenant_id=target_tenant_id, parent_backup_id=parent_backup_id, storage_backend_ids=storage_backend_ids, actor=actor, verify=verify)


def list_backups(*, backup_type: str | None = None, status: str | None = None, scope: str | None = None, limit: int = 50, offset: int = 0) -> dict[str, Any]:
    manager = BackupJobManager()
    queryset = manager.get_queryset()
    if backup_type:
        queryset = queryset.by_type(backup_type)
    if status:
        queryset = queryset.filter(status=status)
    if scope:
        queryset = queryset.by_scope(scope)
    total = queryset.count()
    items = list(queryset.ordered_newest()[max(0, offset):max(0, offset) + max(1, min(limit, 500))])
    return {"total": total, "count": len(items), "backups": [_serialize_backup(backup) for backup in items]}


def _serialize_backup(backup: Any) -> dict[str, Any]:
    return {"id": backup.id, "backup_type": backup.backup_type, "scope": backup.scope, "status": backup.status, "size_bytes": backup.size_bytes, "checksum": backup.checksum, "storage_backend_id": backup.storage_backend_id, "target_tenant_id": backup.target_tenant_id, "parent_backup_id": backup.parent_backup_id, "root_backup_id": backup.root_backup_id, "chain_sequence": backup.chain_sequence, "started_at": backup.started_at.isoformat() if backup.started_at else None, "completed_at": backup.completed_at.isoformat() if backup.completed_at else None, "verified_at": backup.verified_at.isoformat() if backup.verified_at else None, "error_message": backup.error_message}


def get_backup(*, backup_id: int) -> dict[str, Any]:
    backup = BackupJobManager().filter(id=backup_id).first()
    if backup is None:
        raise BackupNotFoundError(f"Backup {backup_id} not found.")
    return _serialize_backup(backup)


def verify_backup(*, backup_id: int, actor: ConfigsActor) -> dict[str, Any]:
    backup = BackupJobManager().filter(id=backup_id).first()
    if backup is None:
        raise BackupNotFoundError(f"Backup {backup_id} not found.")
    return verify_backup_restore(backup=backup, actor=actor)


def verify_checksums(*, backup_id: int, actor: ConfigsActor) -> dict[str, Any]:
    backup = BackupJobManager().filter(id=backup_id).first()
    if backup is None:
        raise BackupNotFoundError(f"Backup {backup_id} not found.")
    return verify_backup_checksums(backup=backup)


def backup_manifests(*, backup_id: int) -> list[dict[str, Any]]:
    return [{"id": manifest.id, "storage_backend_id": manifest.storage_backend_id, "object_key": manifest.object_key, "checksum": manifest.checksum, "size_bytes": manifest.size_bytes, "is_present": manifest.is_present, "checksum_verified": manifest.checksum_verified} for manifest in BackupManifestManager().by_backup(backup_id)]


def cancel_running_backup(*, backup_id: int, reason: str, actor: ConfigsActor) -> dict[str, Any]:
    return cancel_backup(backup_id=backup_id, reason=reason, actor=actor)


def retry_backup(*, backup_id: int, actor: ConfigsActor) -> dict[str, Any]:
    return retry_failed_backup(backup_id=backup_id, actor=actor)


def chain_for_backup(*, backup_id: int) -> list[dict[str, Any]]:
    backup = BackupJobManager().filter(id=backup_id).first()
    if backup is None:
        raise BackupNotFoundError(f"Backup {backup_id} not found.")
    return [_serialize_backup(member) for member in chain_for_restore(backup=backup)]


def validate_backup_chain(*, backup_id: int) -> dict[str, Any]:
    backup = BackupJobManager().filter(id=backup_id).first()
    if backup is None:
        raise BackupNotFoundError(f"Backup {backup_id} not found.")
    return validate_chain(backup=backup)


def prune_backups(*, actor: ConfigsActor, dry_run: bool = True, older_than_days: int | None = None) -> dict[str, Any]:
    cutoff = compute_retention_cutoff(unit="day", amount=older_than_days or ConfigDefaults.BACKUP_DEFAULT_RETENTION_DAILY) if older_than_days else None
    return prune_expired_backups(actor=actor, cutoff=cutoff, dry_run=dry_run)


def prune_single_backup_chain(*, backup_id: int, actor: ConfigsActor) -> dict[str, Any]:
    return prune_backup_chain(backup_id=backup_id, actor=actor)


def backup_summary() -> dict[str, Any]:
    manager = BackupJobManager()
    return {"total": manager.count(), "by_status": manager.count_by_status(), "latest": manager.latest().id if manager.latest() else None, "latest_verified": manager.latest_verified().id if manager.latest_verified() else None, "failed": manager.failed().count(), "unverified": manager.unverified().count()}


def schedule_backup(*, backup_type: str, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", scheduled_at: Any = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.BACKUP_CREATED.value)
    job = create_job(job_type="backup", actor=actor, parameters={"backup_type": backup_type, "scope": scope, "target_tenant_id": target_tenant_id}, scheduled_at=scheduled_at or now())
    emit_success(actor=actor, action=AuditAction.BACKUP_CREATED.value, target_type="platform_job", target_id=str(job.id), parameters={"scheduled": True, "backup_type": backup_type})
    return {"job_id": job.id, "scheduled_at": job.scheduled_at.isoformat() if job.scheduled_at else None}


def latest_restorable_backup(*, backup_type: str | None = None, scope: str | None = None, tenant_id: str | None = None) -> dict[str, Any] | None:
    manager = BackupJobManager()
    queryset = manager.usable_for_restore()
    if backup_type:
        queryset = queryset.by_type(backup_type)
    if scope:
        queryset = queryset.by_scope(scope)
    if tenant_id is not None:
        queryset = queryset.for_tenant(tenant_id)
    backup = queryset.order_by("-completed_at", "-id").first()
    return _serialize_backup(backup) if backup else None


def expired_backups(*, older_than_days: int) -> list[dict[str, Any]]:
    cutoff = compute_retention_cutoff(unit="day", amount=older_than_days)
    return [_serialize_backup(backup) for backup in BackupJobManager().prune_candidates(cutoff=cutoff)]