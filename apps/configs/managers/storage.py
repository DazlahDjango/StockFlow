from __future__ import annotations

from typing import Any

from apps.configs.constants import StorageBackendStatus
from apps.configs.managers.base import SoftDeleteDomainManagerBase, TimestampedManagerBase
from apps.configs.querysets.storage import StorageBackendHealthQuerySet, StorageBackendQuerySet


class StorageBackendManager(SoftDeleteDomainManagerBase):
    def get_queryset(self) -> StorageBackendQuerySet:
        return StorageBackendQuerySet(self.model, using=self._db)

    def enabled(self) -> StorageBackendQuerySet:
        return self.get_queryset().enabled()

    def disabled(self) -> StorageBackendQuerySet:
        return self.get_queryset().disabled()

    def healthy(self) -> StorageBackendQuerySet:
        return self.get_queryset().healthy()

    def degraded(self) -> StorageBackendQuerySet:
        return self.get_queryset().degraded()

    def unhealthy(self) -> StorageBackendQuerySet:
        return self.get_queryset().unhealthy()

    def disabled_status(self) -> StorageBackendQuerySet:
        return self.get_queryset().disabled_status()

    def operational(self) -> StorageBackendQuerySet:
        return self.get_queryset().operational()

    def by_name(self, name: str) -> StorageBackendQuerySet:
        return self.get_queryset().by_name(name)

    def by_type(self, backend_type: str) -> StorageBackendQuerySet:
        return self.get_queryset().by_type(backend_type)

    def local(self) -> StorageBackendQuerySet:
        return self.get_queryset().local()

    def s3(self) -> StorageBackendQuerySet:
        return self.get_queryset().s3()

    def gcs(self) -> StorageBackendQuerySet:
        return self.get_queryset().gcs()

    def azure(self) -> StorageBackendQuerySet:
        return self.get_queryset().azure()

    def nfs(self) -> StorageBackendQuerySet:
        return self.get_queryset().nfs()

    def tape(self) -> StorageBackendQuerySet:
        return self.get_queryset().tape()

    def primary(self) -> StorageBackendQuerySet:
        return self.get_queryset().primary()

    def by_priority(self, priority: int) -> StorageBackendQuerySet:
        return self.get_queryset().by_priority(priority)

    def ordered_by_priority(self) -> StorageBackendQuerySet:
        return self.get_queryset().ordered_by_priority()

    def ordered_for_failover(self) -> StorageBackendQuerySet:
        return self.get_queryset().ordered_for_failover()

    def with_credentials(self) -> StorageBackendQuerySet:
        return self.get_queryset().with_credentials()

    def without_credentials(self) -> StorageBackendQuerySet:
        return self.get_queryset().without_credentials()

    def needs_health_check(self, *, older_than_seconds: int) -> StorageBackendQuerySet:
        return self.get_queryset().needs_health_check(older_than_seconds=older_than_seconds)

    def last_health_check_before(self, moment: Any) -> StorageBackendQuerySet:
        return self.get_queryset().last_health_check_before(moment)

    def with_failures(self) -> StorageBackendQuerySet:
        return self.get_queryset().with_failures()

    def by_consecutive_failures(self, threshold: int) -> StorageBackendQuerySet:
        return self.get_queryset().by_consecutive_failures(threshold)

    def single_primary(self) -> Any:
        return self.get_queryset().single_primary()

    def default_backend(self) -> Any:
        return self.get_queryset().default_backend()

    def get_by_name(self, name: str) -> Any:
        return self.alive().by_name(name).first()

    def require_by_name(self, name: str) -> Any:
        backend = self.get_by_name(name)
        if backend is None:
            raise self.model.DoesNotExist(f"StorageBackend '{name}' does not exist.")
        return backend

    def mark_healthy(self, backend_id: int) -> int:
        return self.filter(id=backend_id).update(status=StorageBackendStatus.HEALTHY.value, consecutive_failures=0, last_checked_at=__import__("django.utils.timezone", fromlist=["now"]).now())

    def mark_degraded(self, backend_id: int, *, reason: str = "") -> int:
        from django.utils import timezone

        backend = self.filter(id=backend_id).first()
        failures = (getattr(backend, "consecutive_failures", 0) or 0) + 1
        return self.filter(id=backend_id).update(status=StorageBackendStatus.DEGRADED.value, consecutive_failures=failures, last_error=reason, last_checked_at=timezone.now())

    def mark_unhealthy(self, backend_id: int, *, reason: str = "") -> int:
        from django.utils import timezone

        backend = self.filter(id=backend_id).first()
        failures = (getattr(backend, "consecutive_failures", 0) or 0) + 1
        return self.filter(id=backend_id).update(status=StorageBackendStatus.UNHEALTHY.value, consecutive_failures=failures, last_error=reason, last_checked_at=timezone.now())

    def mark_disabled_status(self, backend_id: int) -> int:
        return self.filter(id=backend_id).update(status=StorageBackendStatus.DISABLED.value)

    def clear_primary(self) -> int:
        return self.primary().update(is_primary=False)

    def set_primary(self, backend_id: int) -> int:
        self.clear_primary()
        return self.filter(id=backend_id).update(is_primary=True)

    def failover_order(self) -> list[Any]:
        return list(self.ordered_for_failover())


class StorageBackendHealthManager(TimestampedManagerBase):
    def get_queryset(self) -> StorageBackendHealthQuerySet:
        return StorageBackendHealthQuerySet(self.model, using=self._db)

    def by_backend(self, storage_backend_id: int) -> StorageBackendHealthQuerySet:
        return self.get_queryset().by_backend(storage_backend_id)

    def healthy(self) -> StorageBackendHealthQuerySet:
        return self.get_queryset().healthy()

    def degraded(self) -> StorageBackendHealthQuerySet:
        return self.get_queryset().degraded()

    def unhealthy(self) -> StorageBackendHealthQuerySet:
        return self.get_queryset().unhealthy()

    def by_status(self, status: str) -> StorageBackendHealthQuerySet:
        return self.get_queryset().by_status(status)

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_backend(self, storage_backend_id: int) -> Any:
        return self.get_queryset().latest_for_backend(storage_backend_id)

    def latest_per_backend(self) -> list[Any]:
        return self.get_queryset().latest_per_backend()

    def checked_since(self, moment: Any) -> StorageBackendHealthQuerySet:
        return self.get_queryset().checked_since(moment)

    def checked_between(self, start: Any, end: Any) -> StorageBackendHealthQuerySet:
        return self.get_queryset().checked_between(start, end)

    def failed(self) -> StorageBackendHealthQuerySet:
        return self.get_queryset().failed()

    def state_changed(self) -> StorageBackendHealthQuerySet:
        return self.get_queryset().state_changed()

    def prune_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_before(cutoff)

    def record(self, *, storage_backend_id: int, status: str, defaults: dict[str, Any]) -> Any:
        previous = self.latest_for_backend(storage_backend_id)
        previous_status = previous.status if previous is not None else ""
        state_changed = bool(previous_status) and previous_status != status
        payload = {"storage_backend_id": storage_backend_id, "status": status, "previous_status": previous_status, "state_changed": state_changed}
        payload.update(defaults)
        return self.create(**payload)

    def summary_for_backend(self, storage_backend_id: int) -> dict[str, Any]:
        latest = self.latest_for_backend(storage_backend_id)
        if latest is None:
            return {"storage_backend_id": storage_backend_id, "status": "unknown", "checked_at": None}
        return {"storage_backend_id": storage_backend_id, "status": latest.status, "checked_at": latest.checked_at, "latency_ms": getattr(latest, "latency_ms", None)}