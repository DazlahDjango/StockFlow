# apps/reporting/tests/isolation/test_warehouse_scope_isolation.py
import pytest

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.services.snapshot import daily_stock_snapshot
from apps.reporting.tests.factories import DailyStockSnapshotFactory

__all__ = []


def test_snapshot_warehouse_scope_excludes_other_warehouse(
    scope, tenant, reporting_warehouse, reporting_second_warehouse,
):
    in_scope = DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_warehouse)
    out_of_scope = DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_second_warehouse)
    scoped = scope.with_warehouses([reporting_warehouse.pk])
    ids = set(DailyStockSnapshot.objects.for_scope(scoped).values_list("pk", flat=True))
    assert in_scope.pk in ids
    assert out_of_scope.pk not in ids


def test_snapshot_scope_with_no_warehouse_ids_shows_all(scope, tenant, reporting_warehouse, reporting_second_warehouse):
    a = DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_warehouse)
    b = DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_second_warehouse)
    ids = set(DailyStockSnapshot.objects.for_scope(scope).values_list("pk", flat=True))
    assert a.pk in ids and b.pk in ids


def test_snapshot_scope_with_empty_warehouse_ids_returns_none(scope, tenant, reporting_warehouse):
    DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_warehouse)
    empty_scope = scope.with_warehouses([])
    assert DailyStockSnapshot.objects.for_scope(empty_scope).count() == 0


def test_scoped_actor_can_only_read_their_warehouse(scoped_scope, tenant, reporting_warehouse, reporting_second_warehouse):
    """scoped_actor is assigned to reporting_warehouse only; guard must reject scope with other warehouse."""
    from apps.reporting.services.snapshot import daily_stock_snapshot
    DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_warehouse)
    DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_second_warehouse)
    # Guard allows the scoped scope (assigned warehouse)
    rows = daily_stock_snapshot.latest_for_scope(scoped_scope)
    assert all(r.warehouse_id == reporting_warehouse.pk for r in rows)


def test_scoped_actor_blocked_from_other_warehouse_scope(scoped_actor, tenant, reporting_second_warehouse):
    from apps.reporting.access.report_scope import build_report_scope
    from apps.reporting.exceptions import ReportingWarehouseScopeDenied
    from apps.reporting.services.access.guard import ReportingGuard
    bad_scope = build_report_scope(
        tenant=tenant, actor=scoped_actor,
        warehouse_ids=[reporting_second_warehouse.pk],
        timezone_name="UTC",
    )
    with pytest.raises(ReportingWarehouseScopeDenied):
        ReportingGuard.assert_warehouse_match(scoped_actor, bad_scope)