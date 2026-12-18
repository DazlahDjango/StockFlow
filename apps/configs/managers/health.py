from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import HealthStatus, ProbeType
from apps.configs.managers.base import TimestampedManagerBase
from apps.configs.querysets.health import HealthCheckResultQuerySet, HealthProbeDefinitionQuerySet


class HealthProbeDefinitionManager(TimestampedManagerBase):
    def get_queryset(self) -> HealthProbeDefinitionQuerySet:
        return HealthProbeDefinitionQuerySet(self.model, using=self._db)

    def enabled(self) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().enabled()

    def disabled(self) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().disabled()

    def by_module(self, module_id: int) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().by_module(module_id)

    def by_module_label(self, app_label: str) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().by_module_label(app_label)

    def by_probe_type(self, probe_type: str) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().by_probe_type(probe_type)

    def liveness(self) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().liveness()

    def readiness(self) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().readiness()

    def deep(self) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().deep()

    def due(self, moment: Any = None) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().due(moment=moment)

    def overdue(self, moment: Any = None) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().overdue(moment=moment)

    def by_interval(self, interval_seconds: int) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().by_interval(interval_seconds)

    def with_timeout(self) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().with_timeout()

    def public_safe(self) -> HealthProbeDefinitionQuerySet:
        return self.get_queryset().public_safe()

    def for_module(self, module_id: int, probe_type: str) -> HealthProbeDefinitionQuerySet:
        return self.by_module(module_id).by_probe_type(probe_type)

    def due_for_all_modules(self, moment: Any = None) -> list[Any]:
        return list(self.due(moment=moment).select_related("module").order_by("next_run_at", "id"))

    def schedule_next(self, definition_id: int, next_run_at: Any) -> int:
        return self.filter(id=definition_id).update(next_run_at=next_run_at, last_run_at=timezone.now())

    def disable_probe(self, definition_id: int) -> int:
        return self.filter(id=definition_id).update(is_enabled=False)

    def enable_probe(self, definition_id: int) -> int:
        return self.filter(id=definition_id).update(is_enabled=True)

    def upsert_probe(self, *, module_id: int, probe_type: str, defaults: dict[str, Any]) -> tuple[Any, bool]:
        return self.update_or_create(module_id=module_id, probe_type=probe_type, defaults=defaults)

    def remove_probes_for_module(self, module_id: int) -> int:
        return self.by_module(module_id).delete()[0]


class HealthCheckResultManager(TimestampedManagerBase):
    def get_queryset(self) -> HealthCheckResultQuerySet:
        return HealthCheckResultQuerySet(self.model, using=self._db)

    def healthy(self) -> HealthCheckResultQuerySet:
        return self.get_queryset().healthy()

    def degraded(self) -> HealthCheckResultQuerySet:
        return self.get_queryset().degraded()

    def unhealthy(self) -> HealthCheckResultQuerySet:
        return self.get_queryset().unhealthy()

    def unknown(self) -> HealthCheckResultQuerySet:
        return self.get_queryset().unknown()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def by_module(self, module_id: int) -> HealthCheckResultQuerySet:
        return self.get_queryset().by_module(module_id)

    def by_module_label(self, app_label: str) -> HealthCheckResultQuerySet:
        return self.get_queryset().by_module_label(app_label)

    def by_probe_type(self, probe_type: str) -> HealthCheckResultQuerySet:
        return self.get_queryset().by_probe_type(probe_type)

    def by_status(self, status: str) -> HealthCheckResultQuerySet:
        return self.get_queryset().by_status(status)

    def checked_since(self, moment: Any) -> HealthCheckResultQuerySet:
        return self.get_queryset().checked_since(moment)

    def checked_between(self, start: Any, end: Any) -> HealthCheckResultQuerySet:
        return self.get_queryset().checked_between(start, end)

    def checked_before(self, moment: Any) -> HealthCheckResultQuerySet:
        return self.get_queryset().checked_before(moment)

    def latest_per_module(self) -> list[Any]:
        return self.get_queryset().latest_per_module()

    def latest_per_module_and_probe(self) -> list[Any]:
        return self.get_queryset().latest_per_module_and_probe()

    def failed(self) -> HealthCheckResultQuerySet:
        return self.get_queryset().failed()

    def transitions_to(self, status: str) -> HealthCheckResultQuerySet:
        return self.get_queryset().transitions_to(status)

    def state_changed(self) -> HealthCheckResultQuerySet:
        return self.get_queryset().state_changed()

    def slow(self, *, threshold_ms: int = 1000) -> HealthCheckResultQuerySet:
        return self.get_queryset().slow(threshold_ms=threshold_ms)

    def prune_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_before(cutoff)

    def latest_for_module(self, module_id: int) -> Any:
        return self.by_module(module_id).order_by("-checked_at", "-id").first()

    def latest_for_module_and_probe(self, module_id: int, probe_type: str) -> Any:
        return self.by_module(module_id).by_probe_type(probe_type).order_by("-checked_at", "-id").first()

    def record_result(self, *, module_id: int, probe_type: str, status: str, defaults: dict[str, Any]) -> Any:
        previous = self.latest_for_module_and_probe(module_id, probe_type)
        previous_status = previous.status if previous is not None else ""
        state_changed = bool(previous_status) and previous_status != status
        payload = {"module_id": module_id, "probe_type": probe_type, "status": status, "previous_status": previous_status, "state_changed": state_changed, "checked_at": timezone.now()}
        payload.update(defaults)
        return self.create(**payload)

    def module_health_summary(self, module_id: int) -> dict[str, Any]:
        latest = self.latest_for_module(module_id)
        if latest is None:
            return {"module_id": module_id, "status": HealthStatus.UNKNOWN.value, "checked_at": None}
        return {"module_id": module_id, "status": latest.status, "checked_at": latest.checked_at, "latency_ms": getattr(latest, "latency_ms", None)}

    def system_health_summary(self) -> dict[str, Any]:
        latest = self.latest_per_module()
        counts = {"healthy": 0, "degraded": 0, "unhealthy": 0, "unknown": 0}
        for result in latest:
            counts[result.status] = counts.get(result.status, 0) + 1
        if counts["unhealthy"]:
            overall = HealthStatus.UNHEALTHY.value
        elif counts["degraded"]:
            overall = HealthStatus.DEGRADED.value
        elif counts["healthy"] and not counts["unknown"]:
            overall = HealthStatus.HEALTHY.value
        else:
            overall = HealthStatus.UNKNOWN.value
        return {"overall": overall, "counts": counts, "modules_checked": len(latest)}

    def latest_status_for_all_modules(self) -> dict[str, str]:
        return {result.module.app_label: result.status for result in self.latest_per_module().select_related("module")}

    def transitions_since(self, moment: Any) -> list[Any]:
        return list(self.state_changed().filter(checked_at__gte=moment).order_by("checked_at", "id"))