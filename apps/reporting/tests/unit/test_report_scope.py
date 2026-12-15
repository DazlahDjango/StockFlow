# apps/reporting/tests/unit/test_report_scope.py
import pytest
from datetime import date, timedelta

from apps.reporting.access.report_scope import (
    ReportScope,
    ReportScopeError,
    build_report_scope,
    resolve_report_timezone,
)
from apps.reporting.constants import (
    REPORT_PERIOD_DEFAULT_DAYS,
    REPORT_PERIOD_MAX_DAYS,
    REPORT_TIMEZONE_FALLBACK,
)

__all__ = []


def test_report_scope_requires_tenant():
    with pytest.raises(ReportScopeError):
        ReportScope(tenant=None)


def test_report_scope_validates_timezone():
    from apps.reporting.tests.factories.tenancy import TenantFactory
    tenant = TenantFactory.build()
    with pytest.raises(Exception):
        ReportScope(tenant=tenant, timezone_name="Not/AZone")


def test_report_scope_validates_date_range():
    from apps.reporting.tests.factories.tenancy import TenantFactory
    tenant = TenantFactory.build()
    with pytest.raises(Exception):
        ReportScope(tenant=tenant, start_date=date(2026, 12, 15), end_date=date(2026, 12, 1))


def test_report_scope_tenant_id_and_tz(tenant):
    scope = ReportScope(tenant=tenant, timezone_name="UTC")
    assert scope.tenant_id == tenant.pk
    assert scope.tz.key == "UTC"


def test_report_scope_is_warehouse_restricted(tenant):
    unrestricted = ReportScope(tenant=tenant)
    restricted = ReportScope(tenant=tenant, warehouse_ids=frozenset({1, 2}))
    assert unrestricted.is_warehouse_restricted() is False
    assert restricted.is_warehouse_restricted() is True


def test_report_scope_includes_warehouse(tenant):
    unrestricted = ReportScope(tenant=tenant)
    restricted = ReportScope(tenant=tenant, warehouse_ids=frozenset({1, 2}))
    assert unrestricted.includes_warehouse(99) is True
    assert restricted.includes_warehouse(1) is True
    assert restricted.includes_warehouse(99) is False


def test_report_scope_to_payload(tenant):
    scope = ReportScope(
        tenant=tenant,
        warehouse_ids=frozenset({2, 1}),
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 31),
        timezone_name="UTC",
        filters={"status": "active"},
    )
    payload = scope.to_payload()
    assert payload["tenant_id"] == tenant.pk
    assert payload["warehouse_ids"] == [1, 2]
    assert payload["start_date"] == "2026-01-01"
    assert payload["end_date"] == "2026-01-31"
    assert payload["timezone"] == "UTC"
    assert payload["filters"] == {"status": "active"}


def test_report_scope_date_window(tenant):
    scope = ReportScope(
        tenant=tenant,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 31),
        timezone_name="UTC",
    )
    start_dt, end_dt = scope.date_window()
    assert start_dt.date() == date(2026, 1, 1)
    assert start_dt.hour == 0
    assert end_dt.date() == date(2026, 2, 1)
    assert end_dt.hour == 0


def test_report_scope_date_window_without_dates(tenant):
    scope = ReportScope(tenant=tenant)
    with pytest.raises(ReportScopeError):
        scope.date_window()


def test_report_scope_with_window(tenant):
    scope = ReportScope(tenant=tenant, timezone_name="UTC")
    new_scope = scope.with_window(date(2026, 1, 1), date(2026, 1, 31))
    assert new_scope.start_date == date(2026, 1, 1)
    assert new_scope.end_date == date(2026, 1, 31)
    assert new_scope.tenant == tenant


def test_report_scope_with_filters(tenant):
    scope = ReportScope(tenant=tenant, timezone_name="UTC", filters={"status": "active"})
    new_scope = scope.with_filters(priority="high")
    assert new_scope.filters == {"status": "active", "priority": "high"}
    assert scope.filters == {"status": "active"}


def test_report_scope_with_warehouses(tenant):
    scope = ReportScope(tenant=tenant, timezone_name="UTC")
    restricted = scope.with_warehouses([1, 2])
    assert restricted.warehouse_ids == frozenset({1, 2})
    unrestricted = restricted.with_warehouses(None)
    assert unrestricted.warehouse_ids is None


def test_resolve_report_timezone_explicit():
    assert resolve_report_timezone(explicit="Africa/Lagos") == "Africa/Lagos"


def test_resolve_report_timezone_from_tenant(tenant):
    tenant.timezone = "Africa/Nairobi"
    assert resolve_report_timezone(tenant=tenant) == "Africa/Nairobi"


def test_resolve_report_timezone_fallback(tenant):
    tenant.timezone = None
    tenant.settings.timezone = ""
    assert resolve_report_timezone(tenant=tenant) == REPORT_TIMEZONE_FALLBACK


def test_resolve_report_timezone_from_tenant_settings(tenant):
    tenant.timezone = None
    tenant.settings.timezone = "Africa/Nairobi"
    assert resolve_report_timezone(tenant=tenant) == "Africa/Nairobi"


def test_build_report_scope_requires_tenant():
    with pytest.raises(ReportScopeError):
        build_report_scope(tenant=None)


def test_build_report_scope_defaults_to_period(tenant):
    scope = build_report_scope(tenant=tenant, timezone_name="UTC")
    assert scope.start_date is not None
    assert scope.end_date is not None
    assert (scope.end_date - scope.start_date).days + 1 == REPORT_PERIOD_DEFAULT_DAYS


def test_build_report_scope_rejects_oversized_window(tenant):
    with pytest.raises(ReportScopeError):
        build_report_scope(
            tenant=tenant,
            start_date=date(2020, 1, 1),
            end_date=date(2020, 1, 1) + timedelta(days=REPORT_PERIOD_MAX_DAYS + 10),
            timezone_name="UTC",
        )


def test_build_report_scope_accepts_warehouse_ids(tenant):
    scope = build_report_scope(tenant=tenant, warehouse_ids=[1, 2, 3], timezone_name="UTC")
    assert scope.warehouse_ids == frozenset({1, 2, 3})