# apps/reporting/tests/services/snapshot/test_daily_procurement_aggregate.py
from datetime import date, datetime, timezone as dt_timezone

from apps.reporting.models import DailyProcurementAggregate
from apps.reporting.services.snapshot import daily_procurement_aggregate

__all__ = []


def _order(warehouse_id, supplier_id, status, created_at, total_amount):
    from types import SimpleNamespace
    return SimpleNamespace(
        destination_warehouse_id=warehouse_id,
        supplier_id=supplier_id,
        status=status,
        created_at=created_at,
        total_amount=total_amount,
        currency="KES",
    )


def test_upsert_creates_procurement_rows(
    scope, reporting_warehouse, reporting_supplier, reporting_second_supplier, override_provider
):
    day = date(2026, 1, 15)
    ts = datetime(2026, 1, 15, 9, 0, tzinfo=dt_timezone.utc)
    orders = [
        _order(reporting_warehouse.pk, reporting_supplier.pk, "approved", ts, 5000),
        _order(reporting_warehouse.pk, reporting_second_supplier.pk, "partially_received", ts, 3000),
    ]
    override_provider("procurement", "get_purchase_orders", lambda scope, **kw: orders)
    override_provider("procurement", "get_purchase_order_lines", lambda scope, **kw: [])
    count = daily_procurement_aggregate.upsert_for_tenant(scope, day, actor=scope.actor)
    assert count == 2
    assert DailyProcurementAggregate.objects.for_scope(scope).filter(snapshot_date=day).count() == 2


def test_upsert_empty_returns_zero(scope, override_provider):
    override_provider("procurement", "get_purchase_orders", lambda scope, **kw: [])
    override_provider("procurement", "get_purchase_order_lines", lambda scope, **kw: [])
    count = daily_procurement_aggregate.upsert_for_tenant(scope, date(2026, 1, 15), actor=scope.actor)
    assert count == 0