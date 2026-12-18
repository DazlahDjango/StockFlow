from __future__ import annotations

from typing import Any

from celery import shared_task
from celery.utils.log import get_task_logger

from apps.configs.access.actor import ConfigsActor
from apps.configs.services.audit import emit_system_event
from apps.configs.services.health_service import deep_health, prune_history, run_due_probes, system_health
from apps.configs.utils import now, sanitize_error_message


logger = get_task_logger(__name__)


@shared_task(name="configs.health.run_due_probes", bind=True, max_retries=2, default_retry_delay=30)
def health_run_due_probes_task(self: Any) -> dict[str, Any]:
    try:
        results = run_due_probes(checked_by="celery")
        return {"checked": len(results), "at": now().isoformat()}
    except Exception as exc:
        logger.exception("health_run_due_probes failed")
        raise self.retry(exc=exc)


@shared_task(name="configs.health.deep_check")
def health_deep_task() -> dict[str, Any]:
    result = deep_health()
    if result.get("status") != "healthy":
        emit_system_event(action="health_state_changed", target_type="system", target_id="", parameters={"deep_health": result})
    return result


@shared_task(name="configs.health.system_snapshot")
def health_system_snapshot_task() -> dict[str, Any]:
    result = system_health()
    emit_system_event(action="health_state_changed", target_type="system", target_id="", parameters={"system_health": result})
    return result


@shared_task(name="configs.health.prune_history")
def health_prune_history_task() -> dict[str, Any]:
    deleted = prune_history()
    return {"deleted": deleted}