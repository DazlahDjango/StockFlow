from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, BackupType, ConfigDefaults, MaintenanceScope
from apps.configs.exceptions import UpgradeInProgressError, UpgradePreconditionError
from apps.configs.managers.backup import BackupJobManager
from apps.configs.managers.maintenance import MaintenanceWindowManager, PlatformLockManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.backup import create_full_backup
from apps.configs.services.database import dry_run_plan, run_migrations
from apps.configs.services.maintenance_service import complete_window, start_window
from apps.configs.services.registry_service import validate as validate_registry
from apps.configs.utils import generate_correlation_id, now, sanitize_error_message


UPGRADE_LOCK_NAME = "configs:upgrade"


def check_preconditions(*, actor: ConfigsActor) -> dict[str, Any]:
    backup_manager = BackupJobManager()
    verified_full = backup_manager.latest_good_for_restore(backup_type=BackupType.FULL.value)
    registry_validation = validate_registry(actor=actor)
    pending = dry_run_plan()
    lock_manager = PlatformLockManager()
    lock_held = lock_manager.is_lock_held(UPGRADE_LOCK_NAME)
    return {"verified_full_backup": verified_full.id if verified_full else None, "backup_ready": verified_full is not None, "registry_valid": registry_validation.get("valid", False), "pending_migrations": pending.get("pending_count", 0), "upgrade_in_progress": lock_held}


def acquire_upgrade_lock(*, holder: str) -> Any:
    manager = PlatformLockManager()
    lock, acquired = manager.acquire(name=UPGRADE_LOCK_NAME, scope=MaintenanceScope.SYSTEM.value, holder=holder, ttl_seconds=ConfigDefaults.MAINTENANCE_LOCK_TTL_SECONDS, defaults={"description": "Upgrade lock"})
    if not acquired:
        raise UpgradeInProgressError(f"Upgrade lock is held by {lock.holder if lock else 'unknown'}.")
    return lock


def release_upgrade_lock(*, lock_id: int) -> None:
    PlatformLockManager().release(lock_id)


def perform_upgrade(*, actor: ConfigsActor, target_app: str | None = None, backup: bool = True, enter_maintenance: bool = True, require_verified_backup: bool = True) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.UPGRADE_STARTED.value)
    correlation = generate_correlation_id()
    preconditions = check_preconditions(actor=actor)
    if preconditions.get("upgrade_in_progress"):
        raise UpgradeInProgressError("An upgrade is already in progress.")
    lock = acquire_upgrade_lock(holder=f"upgrade:{actor.actor_id}:{now().timestamp()}")
    window = None
    backup_result: dict[str, Any] | None = None
    try:
        emit_success(actor=actor, action=AuditAction.UPGRADE_STARTED.value, target_type="system", target_id="", correlation_id=correlation, parameters={"target_app": target_app, "preconditions": preconditions})
        if enter_maintenance:
            start = now()
            window_manager = MaintenanceWindowManager()
            window = window_manager.schedule(scope=MaintenanceScope.SYSTEM.value, starts_at=start, ends_at=start + timezone.timedelta(minutes=ConfigDefaults.MAINTENANCE_DEFAULT_WINDOW_MINUTES), defaults={"reason": "upgrade", "created_by": actor.actor_id})
            window_manager.start(window.id)
        if backup:
            backup_result = create_full_backup(actor=actor, verify=True)
            if require_verified_backup and not backup_result.get("verification", {}).get("passed"):
                raise UpgradePreconditionError("Backup verification failed; upgrade aborted.")
        migration_result = run_migrations(target_app=target_app, actor=actor)
        emit_success(actor=actor, action=AuditAction.UPGRADE_COMPLETED.value, target_type="system", target_id="", correlation_id=correlation, parameters={"target_app": target_app, "applied_count": migration_result.get("applied_count", 0), "backup_id": backup_result.get("backup_id") if backup_result else None})
        return {"status": "completed", "correlation_id": correlation, "backup": backup_result, "migration": migration_result}
    except Exception as exc:
        emit_failure(actor=actor, action=AuditAction.UPGRADE_FAILED.value, target_type="system", target_id="", correlation_id=correlation, parameters={"error": sanitize_error_message(exc), "target_app": target_app})
        raise
    finally:
        if window is not None:
            try:
                complete_window(window_id=window.id, actor=actor)
            except Exception:
                pass
        try:
            release_upgrade_lock(lock_id=lock.id)
        except Exception:
            pass