from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, HealthStatus, ProbeIntervalSeconds, ProbeType
from apps.configs.exceptions import HealthProbeExecutionError, HealthProbeNotFoundError, HealthProbeTimeoutError
from apps.configs.managers.health import HealthCheckResultManager, HealthProbeDefinitionManager
from apps.configs.managers.registry import RegisteredModuleManager
from apps.configs.registry.probes import execute_probe
from apps.configs.services.audit import emit_system_event
from apps.configs.utils import aggregate_health_ratio, now, sanitize_error_message, severity_from_health


def register_probe(*, module_id: int, probe_type: str, probe_path: str, interval_seconds: int = ProbeIntervalSeconds.NORMAL.value, timeout_seconds: int = 30, is_public_safe: bool = False, is_enabled: bool = True) -> Any:
    manager = HealthProbeDefinitionManager()
    defaults = {"probe_path": probe_path, "interval_seconds": interval_seconds, "timeout_seconds": timeout_seconds, "is_public_safe": is_public_safe, "is_enabled": is_enabled, "next_run_at": now()}
    probe, _ = manager.upsert_probe(module_id=module_id, probe_type=probe_type, defaults=defaults)
    return probe


def remove_probe(*, module_id: int, probe_type: str) -> int:
    manager = HealthProbeDefinitionManager()
    return manager.for_module(module_id, probe_type).delete()[0]


def run_probe(*, probe: Any, checked_by: str = "system") -> dict[str, Any]:
    started = now()
    try:
        result = execute_probe(probe.probe_path)
        status = _normalize_status(result)
        detail = sanitize_error_message(result.get("detail", "") if isinstance(result, dict) else "")
        latency_ms = int((now() - started).total_seconds() * 1000)
        HealthCheckResultManager().record_result(module_id=probe.module_id, probe_type=probe.probe_type, status=status, defaults={"latency_ms": latency_ms, "detail": detail, "checked_at": now(), "checked_by": checked_by})
        return {"module_id": probe.module_id, "probe_type": probe.probe_type, "status": status, "latency_ms": latency_ms, "detail": detail}
    except Exception as exc:
        latency_ms = int((now() - started).total_seconds() * 1000)
        HealthCheckResultManager().record_result(module_id=probe.module_id, probe_type=probe.probe_type, status=HealthStatus.UNHEALTHY.value, defaults={"latency_ms": latency_ms, "detail": sanitize_error_message(exc), "error_message": sanitize_error_message(exc), "checked_at": now(), "checked_by": checked_by})
        return {"module_id": probe.module_id, "probe_type": probe.probe_type, "status": HealthStatus.UNHEALTHY.value, "latency_ms": latency_ms, "error": sanitize_error_message(exc)}


def _normalize_status(result: Any) -> str:
    if isinstance(result, str):
        return result if result in HealthStatus.values() else HealthStatus.HEALTHY.value
    if isinstance(result, dict):
        status = result.get("status", HealthStatus.HEALTHY.value)
        return status if status in HealthStatus.values() else HealthStatus.UNKNOWN.value
    if result is True:
        return HealthStatus.HEALTHY.value
    if result is False:
        return HealthStatus.UNHEALTHY.value
    return HealthStatus.HEALTHY.value


def run_due_probes(*, checked_by: str = "system") -> list[dict[str, Any]]:
    manager = HealthProbeDefinitionManager()
    results: list[dict[str, Any]] = []
    for probe in manager.due_for_all_modules():
        results.append(run_probe(probe=probe, checked_by=checked_by))
        next_run = now() + timezone.timedelta(seconds=probe.interval_seconds)
        manager.schedule_next(probe.id, next_run_at=next_run)
    return results


def run_module_health(*, module_id: int, probe_type: str | None = None, checked_by: str = "system") -> list[dict[str, Any]]:
    manager = HealthProbeDefinitionManager()
    probes = list(manager.by_module(module_id))
    if probe_type:
        probes = [probe for probe in probes if probe.probe_type == probe_type]
    if not probes:
        raise HealthProbeNotFoundError(f"No probes configured for module {module_id}.")
    return [run_probe(probe=probe, checked_by=checked_by) for probe in probes]


def module_health(*, module_id: int) -> dict[str, Any]:
    return HealthCheckResultManager().module_health_summary(module_id)


def system_health() -> dict[str, Any]:
    summary = HealthCheckResultManager().system_health_summary()
    return {"overall": summary["overall"], "modules_checked": summary["modules_checked"], "counts": summary["counts"], "checked_at": now().isoformat()}


def live_health() -> dict[str, Any]:
    return {"status": HealthStatus.HEALTHY.value, "timestamp": now().isoformat()}


def ready_health() -> dict[str, Any]:
    from django.db import connection

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        db_status = HealthStatus.HEALTHY.value
    except Exception:
        db_status = HealthStatus.UNHEALTHY.value
    return {"status": HealthStatus.HEALTHY.value if db_status == HealthStatus.HEALTHY.value else HealthStatus.UNHEALTHY.value, "database": db_status, "timestamp": now().isoformat()}


def deep_health() -> dict[str, Any]:
    from apps.configs.services.storage import build_adapter_for_backend
    from apps.configs.managers.storage import StorageBackendManager

    storage_status = HealthStatus.UNKNOWN.value
    try:
        backends = list(StorageBackendManager().alive().enabled())
        if backends:
            adapter = build_adapter_for_backend(backends[0])
            storage_status = HealthStatus.HEALTHY.value if adapter.health_check().healthy else HealthStatus.UNHEALTHY.value
    except Exception:
        storage_status = HealthStatus.UNHEALTHY.value
    db_check = ready_health()
    overall = severity_from_health([db_check.get("status", HealthStatus.UNKNOWN.value), storage_status])
    return {"status": overall, "database": db_check.get("status"), "storage": storage_status, "timestamp": now().isoformat()}


def health_history(*, module_id: int, since: Any = None, limit: int = 100) -> list[dict[str, Any]]:
    manager = HealthCheckResultManager()
    queryset = manager.by_module(module_id)
    if since is not None:
        queryset = queryset.checked_since(since)
    return [{"id": item.id, "probe_type": item.probe_type, "status": item.status, "latency_ms": item.latency_ms, "checked_at": item.checked_at.isoformat() if item.checked_at else None} for item in queryset.order_by("-checked_at")[:limit]]


def state_transitions(*, since: Any) -> list[dict[str, Any]]:
    manager = HealthCheckResultManager()
    return [{"id": item.id, "module_id": item.module_id, "probe_type": item.probe_type, "previous_status": item.previous_status, "status": item.status, "checked_at": item.checked_at.isoformat() if item.checked_at else None} for item in manager.transitions_since(since)]


def prune_history(*, older_than_days: int = ConfigDefaults.HEALTH_HISTORY_RETENTION_DAYS) -> int:
    cutoff = now() - timezone.timedelta(days=older_than_days)
    return HealthCheckResultManager().prune_before(cutoff)


def trigger_due_probes_job(*, actor: ConfigsActor) -> dict[str, Any]:
    from apps.configs.services.job_service import create_job

    job = create_job(job_type="health_check", actor=actor, parameters={})
    return {"job_id": job.id, "status": job.status}