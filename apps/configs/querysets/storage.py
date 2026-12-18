from __future__ import annotations

from typing import Any

from apps.configs.constants import StorageBackendStatus, StorageBackendType
from apps.configs.querysets.base import SoftDeleteQuerySet, TimestampedQuerySet


class StorageBackendQuerySet(SoftDeleteQuerySet):
    def enabled(self) -> "StorageBackendQuerySet":
        return self.filter(is_enabled=True)

    def disabled(self) -> "StorageBackendQuerySet":
        return self.filter(is_enabled=False)

    def healthy(self) -> "StorageBackendQuerySet":
        return self.filter(status=StorageBackendStatus.HEALTHY.value)

    def degraded(self) -> "StorageBackendQuerySet":
        return self.filter(status=StorageBackendStatus.DEGRADED.value)

    def unhealthy(self) -> "StorageBackendQuerySet":
        return self.filter(status=StorageBackendStatus.UNHEALTHY.value)

    def disabled_status(self) -> "StorageBackendQuerySet":
        return self.filter(status=StorageBackendStatus.DISABLED.value)

    def operational(self) -> "StorageBackendQuerySet":
        return self.enabled().filter(status__in=(StorageBackendStatus.HEALTHY.value, StorageBackendStatus.DEGRADED.value))

    def by_name(self, name: str) -> "StorageBackendQuerySet":
        if not name:
            return self.none()
        return self.filter(name=name)

    def by_type(self, backend_type: str) -> "StorageBackendQuerySet":
        return self.filter(backend_type=backend_type)

    def local(self) -> "StorageBackendQuerySet":
        return self.by_type(StorageBackendType.LOCAL.value)

    def s3(self) -> "StorageBackendQuerySet":
        return self.by_type(StorageBackendType.S3.value)

    def gcs(self) -> "StorageBackendQuerySet":
        return self.by_type(StorageBackendType.GCS.value)

    def azure(self) -> "StorageBackendQuerySet":
        return self.by_type(StorageBackendType.AZURE.value)

    def nfs(self) -> "StorageBackendQuerySet":
        return self.by_type(StorageBackendType.NFS.value)

    def tape(self) -> "StorageBackendQuerySet":
        return self.by_type(StorageBackendType.TAPE.value)

    def primary(self) -> "StorageBackendQuerySet":
        return self.filter(is_primary=True)

    def by_priority(self, priority: int) -> "StorageBackendQuerySet":
        return self.filter(priority=priority)

    def ordered_by_priority(self) -> "StorageBackendQuerySet":
        return self.order_by("-is_primary", "priority", "name", "id")

    def ordered_for_failover(self) -> "StorageBackendQuerySet":
        return self.operational().order_by("-is_primary", "priority", "name", "id")

    def with_credentials(self) -> "StorageBackendQuerySet":
        return self.exclude(encrypted_credentials="")

    def without_credentials(self) -> "StorageBackendQuerySet":
        return self.filter(encrypted_credentials="")

    def needs_health_check(self, *, older_than_seconds: int) -> "StorageBackendQuerySet":
        from django.utils import timezone

        cutoff = timezone.now() - timezone.timedelta(seconds=older_than_seconds)
        return self.enabled().filter(last_checked_at__isnull=True) | self.enabled().filter(last_checked_at__lt=cutoff)

    def last_health_check_before(self, moment: Any) -> "StorageBackendQuerySet":
        return self.filter(last_checked_at__lt=moment)

    def with_failures(self) -> "StorageBackendQuerySet":
        return self.filter(consecutive_failures__gt=0)

    def by_consecutive_failures(self, threshold: int) -> "StorageBackendQuerySet":
        return self.filter(consecutive_failures__gte=threshold)

    def single_primary(self) -> Any:
        return self.primary().first()

    def default_backend(self) -> Any:
        return self.ordered_for_failover().first()


class StorageBackendHealthQuerySet(TimestampedQuerySet):
    def by_backend(self, storage_backend_id: int) -> "StorageBackendHealthQuerySet":
        return self.filter(storage_backend_id=storage_backend_id)

    def healthy(self) -> "StorageBackendHealthQuerySet":
        return self.filter(status=StorageBackendStatus.HEALTHY.value)

    def degraded(self) -> "StorageBackendHealthQuerySet":
        return self.filter(status=StorageBackendStatus.DEGRADED.value)

    def unhealthy(self) -> "StorageBackendHealthQuerySet":
        return self.filter(status=StorageBackendStatus.UNHEALTHY.value)

    def by_status(self, status: str) -> "StorageBackendHealthQuerySet":
        return self.filter(status=status)

    def latest(self) -> Any:
        return self.order_by("-checked_at", "-id").first()

    def latest_for_backend(self, storage_backend_id: int) -> Any:
        return self.by_backend(storage_backend_id).order_by("-checked_at", "-id").first()

    def latest_per_backend(self) -> list[Any]:
        from django.db.models import OuterRef, Subquery

        latest = StorageBackendHealthQuerySet(self.model, using=self._db).filter(storage_backend_id=OuterRef("storage_backend_id")).order_by("-checked_at", "-id").values("id")[:1]
        return list(self.filter(id=Subquery(latest)))

    def checked_since(self, moment: Any) -> "StorageBackendHealthQuerySet":
        return self.filter(checked_at__gte=moment)

    def checked_between(self, start: Any, end: Any) -> "StorageBackendHealthQuerySet":
        return self.filter(checked_at__gte=start, checked_at__lte=end)

    def failed(self) -> "StorageBackendHealthQuerySet":
        return self.filter(status__in=(StorageBackendStatus.DEGRADED.value, StorageBackendStatus.UNHEALTHY.value))

    def state_changed(self) -> "StorageBackendHealthQuerySet":
        return self.filter(state_changed=True)

    def prune_before(self, cutoff: Any) -> int:
        return self.filter(checked_at__lt=cutoff).delete()[0]