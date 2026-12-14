# apps/reporting/tasks/maintenance/prune_old_snapshots.py
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.reporting.models import (
    DailyMovementAggregate,
    DailyProcurementAggregate,
    DailySalesAggregate,
    DailyStockSnapshot,
    DailySupplierAggregate,
    DailyWarehouseAggregate,
)

__all__ = ["prune_old_snapshots"]


@shared_task(name="reporting.tasks.maintenance.prune_old_snapshots")
def prune_old_snapshots(retention_days=365):
    cutoff = timezone.localdate() - timedelta(days=retention_days)
    results = {}
    for model, date_field in (
        (DailyStockSnapshot, "snapshot_date"),
        (DailyMovementAggregate, "snapshot_date"),
        (DailySalesAggregate, "snapshot_date"),
        (DailyProcurementAggregate, "snapshot_date"),
        (DailySupplierAggregate, "snapshot_date"),
        (DailyWarehouseAggregate, "snapshot_date"),
    ):
        qs = model.objects.filter(**{f"{date_field}__lt": cutoff})
        results[model.__name__] = qs.count()
        qs.delete()
    return {"cutoff": cutoff.isoformat(), "deleted": results}