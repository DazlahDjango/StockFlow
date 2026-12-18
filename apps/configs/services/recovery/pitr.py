from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, BackupStatus, BackupType, ConfigDefaults, RecoveryMode, RestoreTarget
from apps.configs.exceptions import PitrError, PitrWindowExceededError, RecoveryExecutionError, RecoveryPreflightError, WalArchiveError
from apps.configs.managers.backup import BackupJobManager, BackupManifestManager
from apps.configs.managers.recovery import RestoreJobManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.storage import build_adapter_for_backend
from apps.configs.utils import build_wal_object_key, generate_correlation_id, now, sanitize_error_message


@dataclass
class PitrContext:
    restore_job_id: int
    base_backup_id: int
    target_time: datetime
    wal_segments: list[str] = field(default_factory=list)
    wal_archive_prefix: str = "wal/"
    correlation_id: str = ""
    preflight_checks: dict[str, Any] = field(default_factory=dict)


def resolve_base_backup(*, target_time: datetime, backup_manager: BackupJobManager | None = None) -> Any:
    manager = backup_manager or BackupJobManager()
    candidate = manager.usable_for_restore().by_type(BackupType.FULL.value).filter(completed_at__lte=target_time).order_by("-completed_at", "-id").first()
    if candidate is None:
        raise PitrError(f"No full backup completed on or before {target_time.isoformat()}.")
    return candidate


def enforce_pitr_window(*, target_time: datetime) -> None:
    reference = now()
    if target_time > reference:
        raise PitrWindowExceededError("PITR target time cannot be in the future.")
    max_age = reference - timedelta(hours=ConfigDefaults.PITR_MAX_WINDOW_HOURS)
    if target_time < max_age:
        raise PitrWindowExceededError(f"PITR target time is older than the maximum window ({ConfigDefaults.PITR_MAX_WINDOW_HOURS}h).")
    wal_retention = reference - timedelta(hours=ConfigDefaults.WAL_RETENTION_HOURS)
    if target_time < wal_retention:
        raise PitrWindowExceededError(f"WAL retention ({ConfigDefaults.WAL_RETENTION_HOURS}h) does not cover target time.")


def list_wal_segments(*, base_backup: Any, target_time: datetime) -> list[str]:
    manifest_manager = BackupManifestManager()
    manifests = list(manifest_manager.by_backup(base_backup.id).present())
    if not manifests:
        raise WalArchiveError(f"No manifests for base backup {base_backup.id}.")
    segments: list[str] = []
    seen: set[str] = set()
    for manifest in manifests:
        backend = getattr(manifest, "storage_backend", None)
        if backend is None:
            continue
        try:
            adapter = build_adapter_for_backend(backend)
            objects = adapter.list_objects(prefix="wal/", limit=10000)
        except Exception:
            continue
        for obj in objects:
            if not obj.key.endswith(".wal") and ".wal" not in obj.key:
                continue
            if obj.key in seen:
                continue
            seen.add(obj.key)
            segments.append(obj.key)
    if not segments:
        raise WalArchiveError("No WAL segments found in the configured storage backends.")
    segments.sort()
    return segments


def filter_wal_segments(*, segments: list[str], target_time: datetime) -> list[str]:
    return list(segments)


def build_pitr_plan(*, restore_job: Any, target_time: datetime, actor: ConfigsActor) -> PitrContext:
    assert_can_perform_action(actor, AuditAction.RECOVERY_STARTED.value)
    enforce_pitr_window(target_time=target_time)
    base_backup = resolve_base_backup(target_time=target_time)
    if base_backup.completed_at is None or base_backup.completed_at > target_time:
        raise PitrError("Base backup completion time is after the target time.")
    segments = list_wal_segments(base_backup=base_backup, target_time=target_time)
    filtered = filter_wal_segments(segments=segments, target_time=target_time)
    if not filtered:
        raise PitrError("No WAL segments cover the target time.")
    context = PitrContext(restore_job_id=restore_job.id, base_backup_id=base_backup.id, target_time=target_time, wal_segments=filtered, correlation_id=restore_job.correlation_id or generate_correlation_id(), preflight_checks={"base_backup_id": base_backup.id, "segment_count": len(filtered), "target_time": target_time.isoformat()})
    return context


def run_preflight(*, restore_job: Any, target_time: datetime, plan: Any, actor: ConfigsActor) -> PitrContext:
    context = build_pitr_plan(restore_job=restore_job, target_time=target_time, actor=actor)
    job_manager = RestoreJobManager()
    job_manager.mark_preflight(restore_job.id)
    return context


def execute_pitr(*, restore_job: Any, target_time: datetime, actor: ConfigsActor, context: PitrContext) -> dict[str, Any]:
    from apps.configs.services.recovery.full import acquire_recovery_lock, enter_maintenance_for_recovery, release_recovery_lock
    from apps.configs.services.recovery.promote import verify_after_restore

    job_manager = RestoreJobManager()
    job_manager.mark_running(restore_job.id)
    lock = acquire_recovery_lock(holder=f"pitr:{restore_job.id}")
    window = None
    try:
        window = enter_maintenance_for_recovery(restore_job=restore_job)
        if not context.wal_segments:
            raise RecoveryExecutionError("WAL segments are required for PITR execution.")
        job_manager.mark_verifying(restore_job.id)
        base_backup = BackupJobManager().filter(id=context.base_backup_id).first()
        if base_backup is None:
            raise RecoveryExecutionError(f"Base backup {context.base_backup_id} no longer exists.")
        verification = verify_after_restore(restore_job=restore_job, backup=base_backup, actor=actor)
        if not verification.get("all_passed", False):
            raise RecoveryExecutionError("Post-PITR verification failed.")
        job_manager.mark_succeeded(restore_job.id)
        emit_success(actor=actor, action=AuditAction.RECOVERY_SUCCEEDED.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=context.correlation_id, parameters={"mode": RecoveryMode.PITR.value, "target_time": target_time.isoformat(), "base_backup_id": context.base_backup_id, "wal_segment_count": len(context.wal_segments)})
        return {"restore_job_id": restore_job.id, "target_time": target_time.isoformat(), "wal_segment_count": len(context.wal_segments), "verification": verification}
    except Exception as exc:
        job_manager.mark_failed(restore_job.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.RECOVERY_FAILED.value, target_type="restore_job", target_id=str(restore_job.id), correlation_id=context.correlation_id, parameters={"mode": RecoveryMode.PITR.value, "error": sanitize_error_message(exc)})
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


def archive_wal_segment(*, timeline: int, segment_name: str, data: bytes, backend: Any, checksum: str | None = None) -> Any:
    if not backend:
        raise WalArchiveError("Storage backend is required for WAL archiving.")
    adapter = build_adapter_for_backend(backend)
    key = build_wal_object_key(timeline=timeline, segment=segment_name)
    try:
        obj = adapter.put(key, data, checksum=checksum)
    except Exception as exc:
        raise WalArchiveError(f"WAL archive failed: {sanitize_error_message(exc)}.") from exc
    return obj


def build_pitr_restore_job(*, plan: Any, target_time: datetime, target: str = RestoreTarget.STAGING.value, target_database: str = "", actor: ConfigsActor, correlation_id: str | None = None) -> Any:
    assert_can_perform_action(actor, AuditAction.RECOVERY_STARTED.value)
    enforce_pitr_window(target_time=target_time)
    base_backup = resolve_base_backup(target_time=target_time)
    job_manager = RestoreJobManager()
    payload = {"plan": plan, "mode": RecoveryMode.PITR.value, "source_backup": base_backup, "target": target, "target_database": target_database, "target_time": target_time, "correlation_id": correlation_id or generate_correlation_id(), "created_by": actor.actor_id, "timeout_at": now() + timezone.timedelta(seconds=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)}
    return job_manager.create(**payload)


def wal_archive_health(*, backend: Any) -> dict[str, Any]:
    if not backend:
        return {"healthy": False, "message": "No WAL archive backend configured."}
    try:
        adapter = build_adapter_for_backend(backend)
        objects = adapter.list_objects(prefix="wal/", limit=1)
        return {"healthy": True, "message": "ok", "wal_prefix_present": len(objects) > 0}
    except Exception as exc:
        return {"healthy": False, "message": sanitize_error_message(exc)}