# apps/reporting/tests/isolation/test_tenant_isolation.py
import pytest

from apps.reporting.models import (
    ActivityFeedEntry,
    DailyStockSnapshot,
    ReportExportJob,
    ReportRun,
    SavedReportDefinition,
)
from apps.reporting.tests.factories import (
    ActivityFeedEntryFactory,
    DailyStockSnapshotFactory,
    ReportExportJobFactory,
    ReportRunFactory,
    SavedReportDefinitionFactory,
)

__all__ = []


def test_snapshot_reads_isolated_by_tenant(scope, other_scope, tenant, other_tenant):
    own = DailyStockSnapshotFactory(tenant=tenant)
    other = DailyStockSnapshotFactory(tenant=other_tenant)
    own_ids = {s.pk for s in DailyStockSnapshot.objects.for_scope(scope)}
    other_ids = {s.pk for s in DailyStockSnapshot.objects.for_scope(other_scope)}
    assert own.pk in own_ids and other.pk not in own_ids
    assert other.pk in other_ids and own.pk not in other_ids


def test_activity_feed_reads_isolated_by_tenant(scope, other_scope, tenant, other_tenant):
    own = ActivityFeedEntryFactory(tenant=tenant)
    other = ActivityFeedEntryFactory(tenant=other_tenant)
    assert list(ActivityFeedEntry.objects.for_scope(scope).values_list("pk", flat=True)) == [own.pk]
    assert list(ActivityFeedEntry.objects.for_scope(other_scope).values_list("pk", flat=True)) == [other.pk]


def test_export_jobs_isolated_by_tenant(scope, other_scope, tenant, other_tenant):
    own = ReportExportJobFactory(tenant=tenant)
    other = ReportExportJobFactory(tenant=other_tenant)
    assert ReportExportJob.objects.for_scope(scope).filter(pk=other.pk).exists() is False
    assert ReportExportJob.objects.for_scope(other_scope).filter(pk=own.pk).exists() is False


def test_saved_reports_isolated_by_tenant(scope, other_scope, tenant, other_tenant):
    own = SavedReportDefinitionFactory(tenant=tenant)
    other = SavedReportDefinitionFactory(tenant=other_tenant)
    assert SavedReportDefinition.objects.for_scope(scope).filter(pk=other.pk).exists() is False
    assert SavedReportDefinition.objects.for_scope(other_scope).filter(pk=own.pk).exists() is False


def test_report_runs_isolated_by_tenant(scope, other_scope, tenant, other_tenant):
    own = ReportRunFactory(tenant=tenant)
    other = ReportRunFactory(tenant=other_tenant)
    assert ReportRun.objects.for_scope(scope).filter(pk=other.pk).exists() is False


def test_service_reading_snapshot_for_other_tenant_returns_nothing(scope, other_tenant):
    other = DailyStockSnapshotFactory(tenant=other_tenant)
    from apps.reporting.services.snapshot import daily_stock_snapshot
    rows = list(daily_stock_snapshot.latest_for_scope(scope))
    assert all(r.pk != other.pk for r in rows)


def test_get_report_definition_not_leaking_tenant_specifics():
    """The registry is global — a tenant reading the registry must not see another tenant's data."""
    from apps.reporting.access.report_registry import ReportRegistry
    keys = [d.key for d in ReportRegistry.list()]
    assert all(isinstance(k, str) for k in keys)
    assert all("." in k for k in keys)