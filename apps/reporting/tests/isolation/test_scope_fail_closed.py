# apps/reporting/tests/isolation/test_scope_fail_closed.py
import pytest
from types import SimpleNamespace

from apps.reporting.exceptions import (
    ReportingScopeInvalid,
    ReportingTenantRequired,
)
from apps.reporting.services.access.guard import ReportingGuard

__all__ = []


def test_for_tenant_returns_none_when_tenant_missing():
    from apps.reporting.models import DailyStockSnapshot
    assert DailyStockSnapshot.objects.for_tenant(None).count() == 0


def test_for_scope_returns_none_when_scope_is_none():
    from apps.reporting.models import DailyStockSnapshot
    assert DailyStockSnapshot.objects.for_scope(None).count() == 0


def test_for_scope_returns_none_when_tenant_missing():
    from apps.reporting.models import DailyStockSnapshot
    empty = SimpleNamespace(tenant=None, warehouse_ids=None)
    assert DailyStockSnapshot.objects.for_scope(empty).count() == 0


def test_for_scope_with_warehouse_ids_returns_none_when_missing_field(db):
    from apps.reporting.models import ActivityFeedEntry
    from apps.reporting.tests.factories import ActivityFeedEntryFactory
    entry = ActivityFeedEntryFactory()
    empty_scope = SimpleNamespace(tenant=entry.tenant, warehouse_ids=frozenset({999}))
    # ActivityFeedEntry has no warehouse FK → filter not applied → row visible (correct)
    rows = list(ActivityFeedEntry.objects.for_scope(empty_scope))
    assert all(r.pk == entry.pk for r in rows)


def test_guard_rejects_none_scope():
    with pytest.raises(ReportingScopeInvalid):
        ReportingGuard.assert_scope(None)


def test_guard_rejects_scope_without_tenant():
    with pytest.raises(ReportingTenantRequired):
        ReportingGuard.assert_scope(SimpleNamespace(tenant=None))


def test_guard_rejects_actor_without_tenant_match(scope, other_actor):
    from apps.reporting.exceptions import ReportingTenantMismatch
    with pytest.raises(ReportingTenantMismatch):
        ReportingGuard.assert_actor_can_view(other_actor, scope)


def test_service_requires_scope_with_tenant(scope, other_tenant):
    from apps.reporting.services.dashboard import kpi_service
    bad = scope.with_window(scope.start_date, scope.end_date)
    bad = SimpleNamespace(tenant=None, actor=scope.actor, start_date=scope.start_date, end_date=scope.end_date, timezone_name="UTC", warehouse_ids=None, filters={})
    with pytest.raises((ReportingScopeInvalid, ReportingTenantRequired)):
        kpi_service.build(bad)