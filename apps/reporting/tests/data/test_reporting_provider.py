# apps/reporting/tests/data/test_reporting_provider.py
import pytest

from apps.reporting.models import (
    ActivityFeedEntry,
    DailyStockSnapshot,
    ReportExportJob,
    ReportRun,
    SavedReportDefinition,
)
from apps.reporting.services.data import reporting as reporting_data
from apps.reporting.tests.factories import (
    ActivityFeedEntryFactory,
    DailyStockSnapshotFactory,
    ReportExportJobFactory,
    ReportRunFactory,
    SavedReportDefinitionFactory,
)

__all__ = []


def test_get_daily_stock_snapshots_returns_only_own_tenant(data_scope, data_tenant, data_other_tenant):
    own = DailyStockSnapshotFactory(tenant=data_tenant)
    other = DailyStockSnapshotFactory(tenant=data_other_tenant)
    result = list(reporting_data.get_daily_stock_snapshots(data_scope))
    ids = {s.pk for s in result}
    assert own.pk in ids
    assert other.pk not in ids


def test_get_daily_stock_snapshots_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(reporting_data.get_daily_stock_snapshots(empty_scope)) == []


def test_get_activity_feed_entries_returns_own_tenant(data_scope, data_tenant, data_other_tenant):
    own = ActivityFeedEntryFactory(tenant=data_tenant)
    other = ActivityFeedEntryFactory(tenant=data_other_tenant)
    result = list(reporting_data.get_activity_feed_entries(data_scope))
    ids = {e.pk for e in result}
    assert own.pk in ids
    assert other.pk not in ids


def test_get_activity_feed_entries_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(reporting_data.get_activity_feed_entries(empty_scope)) == []


def test_get_export_jobs_returns_own_tenant(data_scope, data_tenant, data_other_tenant):
    own = ReportExportJobFactory(tenant=data_tenant)
    other = ReportExportJobFactory(tenant=data_other_tenant)
    result = list(reporting_data.get_export_jobs(data_scope))
    ids = {j.pk for j in result}
    assert own.pk in ids
    assert other.pk not in ids


def test_get_saved_report_definitions_returns_own_tenant(data_scope, data_tenant, data_other_tenant):
    own = SavedReportDefinitionFactory(tenant=data_tenant)
    other = SavedReportDefinitionFactory(tenant=data_other_tenant)
    result = list(reporting_data.get_saved_report_definitions(data_scope))
    ids = {s.pk for s in result}
    assert own.pk in ids
    assert other.pk not in ids


def test_get_report_runs_returns_own_tenant(data_scope, data_tenant, data_other_tenant):
    own = ReportRunFactory(tenant=data_tenant)
    other = ReportRunFactory(tenant=data_other_tenant)
    result = list(reporting_data.get_report_runs(data_scope))
    ids = {r.pk for r in result}
    assert own.pk in ids
    assert other.pk not in ids


def test_get_report_runs_filters_by_report_key(data_scope, data_tenant):
    from apps.reporting.tests.factories import ReportRunFactory
    ReportRunFactory(tenant=data_tenant, report_key="accounts.users.summary")
    ReportRunFactory(tenant=data_tenant, report_key="accounts.mfa.summary")
    result = list(reporting_data.get_report_runs(data_scope, report_key="accounts.mfa.summary"))
    assert len(result) == 1
    assert result[0].report_key == "accounts.mfa.summary"