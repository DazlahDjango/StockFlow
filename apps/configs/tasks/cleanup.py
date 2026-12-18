from __future__ import annotations

from typing import Any

from celery import shared_task
from celery.utils.log import get_task_logger
from django.utils import timezone

from apps.configs.constants import ConfigDefaults
from apps.configs.managers.database import DatabaseInspectionSnapshotManager
from apps.configs.managers.health import HealthCheckResultManager
from apps.configs.managers.jobs import PlatformJobManager
from apps.configs.managers.retention import RetentionRunManager
from apps.configs.managers.risk import RiskSignalManager
from apps.configs.utils import now


logger = get_task_logger(__name__)


@shared_task(name="configs.cleanup.jobs")
def cleanup_jobs_task(*, older_than_days: int = ConfigDefaults.JOB_HISTORY_RETENTION_DAYS) -> dict[str, Any]:
    cutoff = now() - timezone.timedelta(days=older_than_days)
    deleted = PlatformJobManager().prune_terminal_before(cutoff)
    return {"deleted": deleted, "cutoff": cutoff.isoformat()}


@shared_task(name="configs.cleanup.health_history")
def cleanup_health_history_task(*, older_than_days: int = ConfigDefaults.HEALTH_HISTORY_RETENTION_DAYS) -> dict[str, Any]:
    cutoff = now() - timezone.timedelta(days=older_than_days)
    deleted = HealthCheckResultManager().prune_before(cutoff)
    return {"deleted": deleted, "cutoff": cutoff.isoformat()}


@shared_task(name="configs.cleanup.snapshots")
def cleanup_snapshots_task(*, older_than_days: int = 90) -> dict[str, Any]:
    cutoff = now() - timezone.timedelta(days=older_than_days)
    deleted = DatabaseInspectionSnapshotManager().prune_before(cutoff)
    return {"deleted": deleted, "cutoff": cutoff.isoformat()}


@shared_task(name="configs.cleanup.risk_signals")
def cleanup_risk_signals_task(*, older_than_days: int = 90) -> dict[str, Any]:
    cutoff = now() - timezone.timedelta(days=older_than_days)
    deleted = RiskSignalManager().prune_before(cutoff)
    return {"deleted": deleted, "cutoff": cutoff.isoformat()}


@shared_task(name="configs.cleanup.retention_runs")
def cleanup_retention_runs_task(*, older_than_days: int = 90) -> dict[str, Any]:
    cutoff = now() - timezone.timedelta(days=older_than_days)
    deleted = RetentionRunManager().prune_before(cutoff)
    return {"deleted": deleted, "cutoff": cutoff.isoformat()}