# apps/reporting/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.reporting.models import (
    ActivityFeedEntry,
    DailyMovementAggregate,
    DailyProcurementAggregate,
    DailySalesAggregate,
    DailyStockSnapshot,
    DailySupplierAggregate,
    DailyWarehouseAggregate,
    ReportExportJob,
    ReportRun,
    SavedReportDefinition,
)

__all__ = ["register_signals"]


def register_signals():
    _connect_all()


@receiver(post_save, sender=ReportExportJob, dispatch_uid="reporting.export_job.post_save")
def _on_export_job_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=ReportRun, dispatch_uid="reporting.report_run.post_save")
def _on_report_run_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=SavedReportDefinition, dispatch_uid="reporting.saved_report.post_save")
def _on_saved_report_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=ActivityFeedEntry, dispatch_uid="reporting.activity_feed.post_save")
def _on_activity_feed_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=DailyStockSnapshot, dispatch_uid="reporting.daily_stock_snapshot.post_save")
def _on_daily_stock_snapshot_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=DailyMovementAggregate, dispatch_uid="reporting.daily_movement_aggregate.post_save")
def _on_daily_movement_aggregate_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=DailySalesAggregate, dispatch_uid="reporting.daily_sales_aggregate.post_save")
def _on_daily_sales_aggregate_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=DailyProcurementAggregate, dispatch_uid="reporting.daily_procurement_aggregate.post_save")
def _on_daily_procurement_aggregate_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=DailySupplierAggregate, dispatch_uid="reporting.daily_supplier_aggregate.post_save")
def _on_daily_supplier_aggregate_saved(sender, instance, created, **kwargs):
    return None


@receiver(post_save, sender=DailyWarehouseAggregate, dispatch_uid="reporting.daily_warehouse_aggregate.post_save")
def _on_daily_warehouse_aggregate_saved(sender, instance, created, **kwargs):
    return None


def _connect_all():
    return None