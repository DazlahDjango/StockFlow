from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import MaintenanceScope, MaintenanceStatus
from apps.configs.querysets.base import TimestampedQuerySet


class MaintenanceWindowQuerySet(TimestampedQuerySet):
    def scheduled(self) -> "MaintenanceWindowQuerySet":
        return self.filter(status=MaintenanceStatus.SCHEDULED.value)

    def active(self) -> "MaintenanceWindowQuerySet":
        return self.filter(status=MaintenanceStatus.ACTIVE.value)

    def completed(self) -> "MaintenanceWindowQuerySet":
        return self.filter(status=MaintenanceStatus.COMPLETED.value)

    def cancelled(self) -> "MaintenanceWindowQuerySet":
        return self.filter(status=MaintenanceStatus.CANCELLED.value)

    def open(self) -> "MaintenanceWindowQuerySet":
        return self.filter(status__in=(MaintenanceStatus.SCHEDULED.value, MaintenanceStatus.ACTIVE.value))

    def by_scope(self, scope: str) -> "MaintenanceWindowQuerySet":
        return self.filter(scope=scope)

    def system_scope(self) -> "MaintenanceWindowQuerySet":
        return self.by_scope(MaintenanceScope.SYSTEM.value)

    def module_scope(self) -> "MaintenanceWindowQuerySet":
        return self.by_scope(MaintenanceScope.MODULE.value)

    def database_scope(self) -> "MaintenanceWindowQuerySet":
        return self.by_scope(MaintenanceScope.DATABASE.value)

    def storage_scope(self) -> "MaintenanceWindowQuerySet":
        return self.by_scope(MaintenanceScope.STORAGE.value)

    def by_module(self, module_id: int) -> "MaintenanceWindowQuerySet":
        return self.filter(module_id=module_id)

    def by_module_label(self, app_label: str) -> "MaintenanceWindowQuerySet":
        if not app_label:
            return self.none()
        return self.filter(module__app_label=app_label)

    def current(self, moment: Any = None) -> "MaintenanceWindowQuerySet":
        reference = moment or timezone.now()
        return self.active().filter(starts_at__lte=reference, ends_at__gte=reference)

    def upcoming(self, moment: Any = None) -> "MaintenanceWindowQuerySet":
        reference = moment or timezone.now()
        return self.scheduled().filter(starts_at__gt=reference).order_by("starts_at", "id")

    def due_to_start(self, moment: Any = None) -> "MaintenanceWindowQuerySet":
        reference = moment or timezone.now()
        return self.scheduled().filter(starts_at__lte=reference)

    def due_to_end(self, moment: Any = None) -> "MaintenanceWindowQuerySet":
        reference = moment or timezone.now()
        return self.active().filter(ends_at__lte=reference)

    def overlapping(self, start: Any, end: Any) -> "MaintenanceWindowQuerySet":
        return self.open().filter(starts_at__lte=end, ends_at__gte=start)

    def started_since(self, moment: Any) -> "MaintenanceWindowQuerySet":
        return self.filter(started_at__gte=moment)

    def ordered_by_start(self) -> "MaintenanceWindowQuerySet":
        return self.order_by("starts_at", "id")

    def ordered_newest(self) -> "MaintenanceWindowQuerySet":
        return self.order_by("-created_at", "-id")


class MaintenanceOperationQuerySet(TimestampedQuerySet):
    def queued(self) -> "MaintenanceOperationQuerySet":
        return self.filter(status="queued")

    def running(self) -> "MaintenanceOperationQuerySet":
        return self.filter(status="running")

    def succeeded(self) -> "MaintenanceOperationQuerySet":
        return self.filter(status="succeeded")

    def failed(self) -> "MaintenanceOperationQuerySet":
        return self.filter(status="failed")

    def cancelled(self) -> "MaintenanceOperationQuerySet":
        return self.filter(status="cancelled")

    def terminal(self) -> "MaintenanceOperationQuerySet":
        return self.filter(status__in=("succeeded", "failed", "cancelled"))

    def in_flight(self) -> "MaintenanceOperationQuerySet":
        return self.filter(status__in=("queued", "running"))

    def by_window(self, window_id: int) -> "MaintenanceOperationQuerySet":
        return self.filter(window_id=window_id)

    def by_scope(self, scope: str) -> "MaintenanceOperationQuerySet":
        return self.filter(scope=scope)

    def by_module(self, module_id: int) -> "MaintenanceOperationQuerySet":
        return self.filter(module_id=module_id)

    def latest(self) -> Any:
        return self.order_by("-created_at", "-id").first()

    def latest_for_window(self, window_id: int) -> Any:
        return self.by_window(window_id).order_by("-created_at", "-id").first()

    def started_since(self, moment: Any) -> "MaintenanceOperationQuerySet":
        return self.filter(started_at__gte=moment)

    def overdue(self, moment: Any = None) -> "MaintenanceOperationQuerySet":
        reference = moment or timezone.now()
        return self.in_flight().filter(timeout_at__isnull=False, timeout_at__lt=reference)

    def ordered_for_execution(self) -> "MaintenanceOperationQuerySet":
        return self.queued().order_by("priority_rank", "scheduled_at", "created_at", "id")

    def ordered_newest(self) -> "MaintenanceOperationQuerySet":
        return self.order_by("-created_at", "-id")


class PlatformLockQuerySet(TimestampedQuerySet):
    def held(self) -> "PlatformLockQuerySet":
        return self.filter(is_held=True)

    def released(self) -> "PlatformLockQuerySet":
        return self.filter(is_held=False)

    def by_name(self, name: str) -> "PlatformLockQuerySet":
        if not name:
            return self.none()
        return self.filter(name=name)

    def by_scope(self, scope: str) -> "PlatformLockQuerySet":
        return self.filter(scope=scope)

    def by_module(self, module_id: int) -> "PlatformLockQuerySet":
        return self.filter(module_id=module_id)

    def active(self, moment: Any = None) -> "PlatformLockQuerySet":
        reference = moment or timezone.now()
        return self.held().filter(expires_at__gte=reference)

    def expired(self, moment: Any = None) -> "PlatformLockQuerySet":
        reference = moment or timezone.now()
        return self.held().filter(expires_at__lt=reference)

    def held_by(self, holder: str) -> "PlatformLockQuerySet":
        if not holder:
            return self.none()
        return self.filter(holder=holder)

    def for_target(self, scope: str, module_id: int | None = None) -> "PlatformLockQuerySet":
        if module_id is None:
            return self.by_scope(scope).filter(module_id__isnull=True)
        return self.by_scope(scope).filter(module_id=module_id)

    def is_lock_held(self, name: str, moment: Any = None) -> bool:
        return self.by_name(name).active(moment=moment).exists()

    def current_holder(self, name: str, moment: Any = None) -> str | None:
        lock = self.by_name(name).active(moment=moment).first()
        return lock.holder if lock else None

    def expired_for_cleanup(self, moment: Any = None) -> "PlatformLockQuerySet":
        return self.expired(moment=moment)

    def ordered_oldest(self) -> "PlatformLockQuerySet":
        return self.order_by("created_at", "id")