from __future__ import annotations

from typing import Any

from celery import shared_task
from celery.utils.log import get_task_logger

from apps.configs.access.actor import ConfigsActor
from apps.configs.services.risk_service import ingest_signals, run_assessment
from apps.configs.utils import now


logger = get_task_logger(__name__)


@shared_task(name="configs.risk.ingest_signals")
def risk_ingest_signals_task() -> dict[str, Any]:
    signals = ingest_signals(actor=ConfigsActor.system())
    return {"signals_raised": len(signals), "at": now().isoformat()}


@shared_task(name="configs.risk.periodic_assessment")
def risk_periodic_assessment_task() -> dict[str, Any]:
    return run_assessment(actor=ConfigsActor.system(), trigger="scheduled")