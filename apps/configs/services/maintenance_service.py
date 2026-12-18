from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, MaintenanceScope, MaintenanceStatus
from apps.configs.exceptions import MaintenanceLockError, MaintenanceLockHeldError, MaintenanceWindowNotFoundError, MaintenanceWindowOverlapError, MaintenanceSystemScopeError
from apps.configs.managers.maintenance import MaintenanceOperationManager, MaintenanceWindowManager, PlatformLockManager
from apps.configs.services.audit import emit_success
from apps.configs.utils import now


def schedule_window(*, scope: str, starts_at: Any, ends_at: Any, actor: ConfigsActor, module_id: int | None = None, reason: str = "") -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MAINTENANCE_SCHEDULED.value)
    if ends_at <= starts_at:
        raise MaintenanceLockError("Maintenance window end must be after start.")
    manager = MaintenanceWindowManager()
    overlapping = list(manager.overlapping(start=starts_at, end=ends_at).by_scope(scope))
    if overlapping:
        raise MaintenanceWindowOverlapError(f"Window overlaps existing maintenance: {[window.id for window in overlapping]}.")
    window = manager.schedule(scope=scope, starts_at=starts_at, ends_at=ends_at, defaults={"module_id": module_id, "reason": reason, "created_by": actor.actor_id})
    emit_success(actor=actor, action=AuditAction.MAINTENANCE_SCHEDULED.value, target_type="maintenance_window", target_id=str(window.id), parameters={"scope": scope, "starts_at": starts_at.isoformat(), "ends_at": ends_at.isoformat()})
    return _serialize_window(window)


def start_window(*, window_id: int, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MAINTENANCE_STARTED.value)
    manager = MaintenanceWindowManager()
    window = manager.filter(id=window_id).first()
    if window is None:
        raise MaintenanceWindowNotFoundError(f"Maintenance window {window_id} not found.")
    manager.start(window_id)
    emit_success(actor=actor, action=AuditAction.MAINTENANCE_STARTED.value, target_type="maintenance_window", target_id=str(window_id), parameters={"scope": window.scope})
    return _serialize_window(manager.filter(id=window_id).first())


def complete_window(*, window_id: int, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MAINTENANCE_ENDED.value)
    manager = MaintenanceWindowManager()
    window = manager.filter(id=window_id).first()
    if window is None:
        raise MaintenanceWindowNotFoundError(f"Maintenance window {window_id} not found.")
    manager.complete(window_id)
    emit_success(actor=actor, action=AuditAction.MAINTENANCE_ENDED.value, target_type="maintenance_window", target_id=str(window_id), parameters={"scope": window.scope})
    return _serialize_window(manager.filter(id=window_id).first())


def cancel_window(*, window_id: int, reason: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MAINTENANCE_CANCELLED.value)
    manager = MaintenanceWindowManager()
    window = manager.filter(id=window_id).first()
    if window is None:
        raise MaintenanceWindowNotFoundError(f"Maintenance window {window_id} not found.")
    manager.cancel(window_id, reason=reason)
    emit_success(actor=actor, action=AuditAction.MAINTENANCE_CANCELLED.value, target_type="maintenance_window", target_id=str(window_id), parameters={"scope": window.scope, "reason": reason})
    return _serialize_window(manager.filter(id=window_id).first())


def is_under_maintenance(*, scope: str, module_id: int | None = None, moment: Any = None) -> bool:
    return MaintenanceWindowManager().is_under_maintenance(scope=scope, module_id=module_id, moment=moment)


def current_windows(*, moment: Any = None) -> list[dict[str, Any]]:
    return [_serialize_window(window) for window in MaintenanceWindowManager().current(moment=moment)]


def upcoming_windows(*, limit: int = 20) -> list[dict[str, Any]]:
    return [_serialize_window(window) for window in MaintenanceWindowManager().upcoming()[:limit]]


def enter_system_maintenance(*, actor: ConfigsActor, duration_minutes: int = ConfigDefaults.MAINTENANCE_DEFAULT_WINDOW_MINUTES, reason: str = "") -> dict[str, Any]:
    start = now()
    end = start + timezone.timedelta(minutes=duration_minutes)
    window = schedule_window(scope=MaintenanceScope.SYSTEM.value, starts_at=start, ends_at=end, actor=actor, reason=reason)
    return start_window(window_id=window["id"], actor=actor)


def exit_system_maintenance(*, actor: ConfigsActor) -> dict[str, Any] | None:
    active = MaintenanceWindowManager().active_system_window()
    if active is None:
        return None
    return complete_window(window_id=active.id, actor=actor)


def acquire_lock(*, name: str, scope: str, holder: str, ttl_seconds: int = ConfigDefaults.MAINTENANCE_LOCK_TTL_SECONDS, module_id: int | None = None) -> dict[str, Any]:
    manager = PlatformLockManager()
    lock, acquired = manager.acquire(name=name, scope=scope, holder=holder, ttl_seconds=ttl_seconds, module_id=module_id)
    if not acquired:
        raise MaintenanceLockHeldError(f"Lock '{name}' is held by {lock.holder if lock else 'unknown'}.")
    return {"lock_id": lock.id, "name": lock.name, "holder": lock.holder, "expires_at": lock.expires_at.isoformat() if lock.expires_at else None}


def release_lock(*, lock_id: int) -> None:
    PlatformLockManager().release(lock_id)


def release_lock_by_name(*, name: str) -> int:
    return PlatformLockManager().release_by_name(name)


def extend_lock(*, lock_id: int, ttl_seconds: int) -> dict[str, Any]:
    PlatformLockManager().extend(lock_id, ttl_seconds=ttl_seconds)
    return {"lock_id": lock_id, "extended": True}


def is_lock_held(*, name: str, moment: Any = None) -> bool:
    return PlatformLockManager().is_lock_held(name, moment=moment)


def current_holder(*, name: str, moment: Any = None) -> str | None:
    return PlatformLockManager().current_holder(name, moment=moment)


def sweep_expired_locks() -> int:
    return PlatformLockManager().force_release_expired()


def enqueue_operation(*, scope: str, operation_type: str, actor: ConfigsActor, module_id: int | None = None, details: dict[str, Any] | None = None) -> dict[str, Any]:
    manager = MaintenanceOperationManager()
    operation = manager.enqueue(scope=scope, operation_type=operation_type, defaults={"module_id": module_id, "created_by": actor.actor_id, "details": details or {}})
    return _serialize_operation(operation)


def _serialize_window(window: Any) -> dict[str, Any]:
    return {"id": window.id, "scope": window.scope, "module_id": window.module_id, "status": window.status, "starts_at": window.starts_at.isoformat() if window.starts_at else None, "ends_at": window.ends_at.isoformat() if window.ends_at else None, "started_at": window.started_at.isoformat() if window.started_at else None, "ended_at": window.ended_at.isoformat() if window.ended_at else None, "reason": window.reason}


def _serialize_operation(operation: Any) -> dict[str, Any]:
    return {"id": operation.id, "scope": operation.scope, "module_id": operation.module_id, "operation_type": operation.operation_type, "status": operation.status, "scheduled_at": operation.scheduled_at.isoformat() if operation.scheduled_at else None}