from __future__ import annotations

from typing import Any

from celery import shared_task
from celery.utils.log import get_task_logger

from apps.configs.access.actor import ConfigsActor
from apps.configs.services.recovery_service import schedule_dr_drill
from apps.configs.managers.recovery import RestoreJobManager
from apps.configs.services.recovery.promote import build_verification_report


logger = get_task_logger(__name__)


@shared_task(name="configs.recovery.dr_drill", bind=True, max_retries=1, default_retry_delay=300)
def recovery_dr_drill_task(self: Any, *, plan_id: int | None = None) -> dict[str, Any]:
    try:
        return schedule_dr_drill(actor=ConfigsActor.system(), plan_id=plan_id)
    except Exception as exc:
        logger.exception("recovery_dr_drill failed")
        raise self.retry(exc=exc)


@shared_task(name="configs.recovery.verify_staged")
def recovery_verify_staged_task(*, limit: int = 20) -> list[dict[str, Any]]:
    jobs = list(RestoreJobManager().succeeded().not_promoted().order_by("-completed_at")[:limit])
    results: list[dict[str, Any]] = []
    for job in jobs:
        report = build_verification_report(restore_job=job, backup=getattr(job, "source_backup", None))
        results.append({"restore_job_id": job.id, "all_passed": report.get("all_passed", False), "failed": report.get("failed", [])})
    return results