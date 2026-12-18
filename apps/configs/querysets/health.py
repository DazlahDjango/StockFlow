from __future__ import annotations

from typing import Any

from django.utils import timezone
from django.db import models
from apps.configs.constants import HealthStatus, ProbeType
from apps.configs.querysets.base import TimestampedQuerySet


class HealthProbeDefinitionQuerySet(TimestampedQuerySet):
    def enabled(self) -> "HealthProbeDefinitionQuerySet":
        return self.filter(is_enabled=True)

    def disabled(self) -> "HealthProbeDefinitionQuerySet":
        return self.filter(is_enabled=False)

    def by_module(self, module_id: int) -> "HealthProbeDefinitionQuerySet":
        return self.filter(module_id=module_id)

    def by_module_label(self, app_label: str) -> "HealthProbeDefinitionQuerySet":
        if not app_label:
            return self.none()
        return self.filter(module__app_label=app_label)

    def by_probe_type(self, probe_type: str) -> "HealthProbeDefinitionQuerySet":
        return self.filter(probe_type=probe_type)

    def liveness(self) -> "HealthProbeDefinitionQuerySet":
        return self.by_probe_type(ProbeType.LIVENESS.value)

    def readiness(self) -> "HealthProbeDefinitionQuerySet":
        return self.by_probe_type(ProbeType.READINESS.value)

    def deep(self) -> "HealthProbeDefinitionQuerySet":
        return self.by_probe_type(ProbeType.DEEP.value)

    def due(self, moment: Any = None) -> "HealthProbeDefinitionQuerySet":
        reference = moment or timezone.now()
        return self.enabled().filter(next_run_at__isnull=False, next_run_at__lte=reference)

    def overdue(self, moment: Any = None) -> "HealthProbeDefinitionQuerySet":
        reference = moment or timezone.now()
        return self.enabled().filter(next_run_at__isnull=False, next_run_at__lt=reference)

    def by_interval(self, interval_seconds: int) -> "HealthProbeDefinitionQuerySet":
        return self.filter(interval_seconds=interval_seconds)

    def with_timeout(self) -> "HealthProbeDefinitionQuerySet":
        return self.filter(timeout_seconds__gt=0)

    def public_safe(self) -> "HealthProbeDefinitionQuerySet":
        return self.filter(is_public_safe=True)


class HealthCheckResultQuerySet(TimestampedQuerySet):
    def healthy(self) -> "HealthCheckResultQuerySet":
        return self.filter(status=HealthStatus.HEALTHY.value)

    def degraded(self) -> "HealthCheckResultQuerySet":
        return self.filter(status=HealthStatus.DEGRADED.value)

    def unhealthy(self) -> "HealthCheckResultQuerySet":
        return self.filter(status=HealthStatus.UNHEALTHY.value)

    def unknown(self) -> "HealthCheckResultQuerySet":
        return self.filter(status=HealthStatus.UNKNOWN.value)

    def latest(self) -> Any:
        return self.order_by("-checked_at", "-id").first()

    def by_module(self, module_id: int) -> "HealthCheckResultQuerySet":
        return self.filter(module_id=module_id)

    def by_module_label(self, app_label: str) -> "HealthCheckResultQuerySet":
        if not app_label:
            return self.none()
        return self.filter(module__app_label=app_label)

    def by_probe_type(self, probe_type: str) -> "HealthCheckResultQuerySet":
        return self.filter(probe_type=probe_type)

    def by_status(self, status: str) -> "HealthCheckResultQuerySet":
        return self.filter(status=status)

    def checked_since(self, moment: Any) -> "HealthCheckResultQuerySet":
        return self.filter(checked_at__gte=moment)

    def checked_between(self, start: Any, end: Any) -> "HealthCheckResultQuerySet":
        return self.filter(checked_at__gte=start, checked_at__lte=end)

    def checked_before(self, moment: Any) -> "HealthCheckResultQuerySet":
        return self.filter(checked_at__lt=moment)

    def latest_per_module(self) -> list[Any]:
        from django.db.models import OuterRef, Subquery

        latest = HealthCheckResultQuerySet(self.model, using=self._db).filter(module_id=OuterRef("module_id")).order_by("-checked_at", "-id").values("id")[:1]
        return list(self.filter(id=Subquery(latest)))

    def latest_per_module_and_probe(self) -> list[Any]:
        from django.db.models import OuterRef, Subquery

        latest = HealthCheckResultQuerySet(self.model, using=self._db).filter(module_id=OuterRef("module_id"), probe_type=OuterRef("probe_type")).order_by("-checked_at", "-id").values("id")[:1]
        return list(self.filter(id=Subquery(latest)))

    def failed(self) -> "HealthCheckResultQuerySet":
        return self.filter(status__in=(HealthStatus.DEGRADED.value, HealthStatus.UNHEALTHY.value))

    def transitions_to(self, status: str) -> "HealthCheckResultQuerySet":
        return self.filter(previous_status__isnull=False, previous_status__lt=status, status=status)

    def state_changed(self) -> "HealthCheckResultQuerySet":
        return self.exclude(previous_status="").exclude(previous_status=None).exclude(previous_status=models.F("status")) if False else self.filter(state_changed=True)

    def slow(self, *, threshold_ms: int = 1000) -> "HealthCheckResultQuerySet":
        return self.filter(latency_ms__gte=threshold_ms)

    def prune_before(self, cutoff: Any) -> int:
        return self.filter(checked_at__lt=cutoff).delete()[0]