from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import MaintenanceScope, MaintenanceStatus
from apps.configs.managers.base import TimestampedManagerBase
from apps.configs.querysets.maintenance import MaintenanceOperationQuerySet, MaintenanceWindowQuerySet, PlatformLockQuerySet


class MaintenanceWindowManager(TimestampedManagerBase):
    def get_queryset(self) -> MaintenanceWindowQuerySet:
        return MaintenanceWindowQuerySet(self.model, using=self._db)

    def scheduled(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().scheduled()

    def active(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().active()

    def completed(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().completed()

    def cancelled(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().cancelled()

    def open(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().open()

    def by_scope(self, scope: str) -> MaintenanceWindowQuerySet:
        return self.get_queryset().by_scope(scope)

    def system_scope(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().system_scope()

    def module_scope(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().module_scope()

    def database_scope(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().database_scope()

    def storage_scope(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().storage_scope()

    def by_module(self, module_id: int) -> MaintenanceWindowQuerySet:
        return self.get_queryset().by_module(module_id)

    def by_module_label(self, app_label: str) -> MaintenanceWindowQuerySet:
        return self.get_queryset().by_module_label(app_label)

    def current(self, moment: Any = None) -> MaintenanceWindowQuerySet:
        return self.get_queryset().current(moment=moment)

    def upcoming(self, moment: Any = None) -> MaintenanceWindowQuerySet:
        return self.get_queryset().upcoming(moment=moment)

    def due_to_start(self, moment: Any = None) -> MaintenanceWindowQuerySet:
        return self.get_queryset().due_to_start(moment=moment)

    def due_to_end(self, moment: Any = None) -> MaintenanceWindowQuerySet:
        return self.get_queryset().due_to_end(moment=moment)

    def overlapping(self, start: Any, end: Any) -> MaintenanceWindowQuerySet:
        return self.get_queryset().overlapping(start, end)

    def started_since(self, moment: Any) -> MaintenanceWindowQuerySet:
        return self.get_queryset().started_since(moment)

    def ordered_by_start(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().ordered_by_start()

    def ordered_newest(self) -> MaintenanceWindowQuerySet:
        return self.get_queryset().ordered_newest()

    def schedule(self, *, scope: str, starts_at: Any, ends_at: Any, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"scope": scope, "starts_at": starts_at, "ends_at": ends_at, "status": MaintenanceStatus.SCHEDULED.value}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def start(self, window_id: int) -> int:
        return self.filter(id=window_id).update(status=MaintenanceStatus.ACTIVE.value, started_at=timezone.now())

    def complete(self, window_id: int) -> int:
        return self.filter(id=window_id).update(status=MaintenanceStatus.COMPLETED.value, ended_at=timezone.now())

    def cancel(self, window_id: int, *, reason: str = "") -> int:
        return self.filter(id=window_id).update(status=MaintenanceStatus.CANCELLED.value, ended_at=timezone.now(), cancel_reason=reason)

    def is_under_maintenance(self, *, scope: str, module_id: int | None = None, moment: Any = None) -> bool:
        queryset = self.current(moment=moment).by_scope(scope)
        if module_id is not None:
            queryset = queryset.by_module(module_id)
        return queryset.exists()

    def active_system_window(self, moment: Any = None) -> Any:
        return self.current(moment=moment).system_scope().first()

    def active_windows_for_module(self, module_id: int, moment: Any = None) -> list[Any]:
        return list(self.current(moment=moment).module_scope().by_module(module_id))


class MaintenanceOperationManager(TimestampedManagerBase):
    def get_queryset(self) -> MaintenanceOperationQuerySet:
        return MaintenanceOperationQuerySet(self.model, using=self._db)

    def queued(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().queued()

    def running(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().running()

    def succeeded(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().succeeded()

    def failed(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().failed()

    def cancelled(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().cancelled()

    def terminal(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().terminal()

    def in_flight(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().in_flight()

    def by_window(self, window_id: int) -> MaintenanceOperationQuerySet:
        return self.get_queryset().by_window(window_id)

    def by_scope(self, scope: str) -> MaintenanceOperationQuerySet:
        return self.get_queryset().by_scope(scope)

    def by_module(self, module_id: int) -> MaintenanceOperationQuerySet:
        return self.get_queryset().by_module(module_id)

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_window(self, window_id: int) -> Any:
        return self.get_queryset().latest_for_window(window_id)

    def started_since(self, moment: Any) -> MaintenanceOperationQuerySet:
        return self.get_queryset().started_since(moment)

    def overdue(self, moment: Any = None) -> MaintenanceOperationQuerySet:
        return self.get_queryset().overdue(moment=moment)

    def ordered_for_execution(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().ordered_for_execution()

    def ordered_newest(self) -> MaintenanceOperationQuerySet:
        return self.get_queryset().ordered_newest()

    def enqueue(self, *, scope: str, operation_type: str, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"scope": scope, "operation_type": operation_type, "status": "queued"}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def mark_running(self, operation_id: int) -> int:
        return self.filter(id=operation_id).update(status="running", started_at=timezone.now())

    def mark_succeeded(self, operation_id: int, *, outcome: str = "") -> int:
        return self.filter(id=operation_id).update(status="succeeded", completed_at=timezone.now(), outcome=outcome)

    def mark_failed(self, operation_id: int, *, error: str) -> int:
        return self.filter(id=operation_id).update(status="failed", completed_at=timezone.now(), error_message=error)

    def mark_cancelled(self, operation_id: int, *, reason: str = "") -> int:
        return self.filter(id=operation_id).update(status="cancelled", completed_at=timezone.now(), error_message=reason)


class PlatformLockManager(TimestampedManagerBase):
    def get_queryset(self) -> PlatformLockQuerySet:
        return PlatformLockQuerySet(self.model, using=self._db)

    def held(self) -> PlatformLockQuerySet:
        return self.get_queryset().held()

    def released(self) -> PlatformLockQuerySet:
        return self.get_queryset().released()

    def by_name(self, name: str) -> PlatformLockQuerySet:
        return self.get_queryset().by_name(name)

    def by_scope(self, scope: str) -> PlatformLockQuerySet:
        return self.get_queryset().by_scope(scope)

    def by_module(self, module_id: int) -> PlatformLockQuerySet:
        return self.get_queryset().by_module(module_id)

    def active(self, moment: Any = None) -> PlatformLockQuerySet:
        return self.get_queryset().active(moment=moment)

    def expired(self, moment: Any = None) -> PlatformLockQuerySet:
        return self.get_queryset().expired(moment=moment)

    def held_by(self, holder: str) -> PlatformLockQuerySet:
        return self.get_queryset().held_by(holder)

    def for_target(self, scope: str, module_id: int | None = None) -> PlatformLockQuerySet:
        return self.get_queryset().for_target(scope, module_id)

    def is_lock_held(self, name: str, moment: Any = None) -> bool:
        return self.get_queryset().is_lock_held(name, moment=moment)

    def current_holder(self, name: str, moment: Any = None) -> str | None:
        return self.get_queryset().current_holder(name, moment=moment)

    def expired_for_cleanup(self, moment: Any = None) -> PlatformLockQuerySet:
        return self.get_queryset().expired_for_cleanup(moment=moment)

    def ordered_oldest(self) -> PlatformLockQuerySet:
        return self.get_queryset().ordered_oldest()

    def acquire(self, *, name: str, scope: str, holder: str, ttl_seconds: int, module_id: int | None = None, defaults: dict[str, Any] | None = None) -> tuple[Any | None, bool]:
        now = timezone.now()
        existing = self.by_name(name).active(moment=now).first()
        if existing is not None:
            return existing, False
        expires_at = now + timezone.timedelta(seconds=ttl_seconds)
        payload = {"name": name, "scope": scope, "holder": holder, "is_held": True, "acquired_at": now, "expires_at": expires_at}
        if module_id is not None:
            payload["module_id"] = module_id
        if defaults:
            payload.update(defaults)
        return self.create(**payload), True

    def release(self, lock_id: int) -> int:
        return self.filter(id=lock_id).update(is_held=False, released_at=timezone.now())

    def release_by_name(self, name: str) -> int:
        return self.by_name(name).held().update(is_held=False, released_at=timezone.now())

    def extend(self, lock_id: int, *, ttl_seconds: int) -> int:
        new_expiry = timezone.now() + timezone.timedelta(seconds=ttl_seconds)
        return self.filter(id=lock_id).update(expires_at=new_expiry)

    def force_release_expired(self) -> int:
        return self.expired().held().update(is_held=False, released_at=timezone.now())

    def release_all_for_holder(self, holder: str) -> int:
        return self.held_by(holder).held().update(is_held=False, released_at=timezone.now())