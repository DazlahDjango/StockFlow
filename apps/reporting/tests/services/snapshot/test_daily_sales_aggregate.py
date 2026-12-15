# apps/reporting/tests/services/snapshot/test_daily_sales_aggregate.py
from datetime import date, datetime, timezone as dt_timezone

from apps.reporting.models import DailySalesAggregate
from apps.reporting.services.snapshot import daily_sales_aggregate

__all__ = []


def _order(warehouse_id, customer_id, status, created_at, total_amount, total_ordered_quantity):
    from types import SimpleNamespace
    return SimpleNamespace(
        warehouse_id=warehouse_id,
        customer_id=customer_id,
        status=status,
        created_at=created_at,
        total_amount=total_amount,
        total_ordered_quantity=total_ordered_quantity,
        total_reserved_quantity=0,
        total_fulfilled_quantity=0,
        total_dispatched_quantity=0,
        total_returned_quantity=0,
        currency="KES",
    )


def test_upsert_aggregates_orders(
    scope, reporting_warehouse, reporting_customer, reporting_second_customer, override_provider
):
    day = date(2026, 1, 15)
    ts = datetime(2026, 1, 15, 10, 0, tzinfo=dt_timezone.utc)
    orders = [
        _order(reporting_warehouse.pk, reporting_customer.pk, "confirmed", ts, 1000, 5),
        _order(reporting_warehouse.pk, reporting_customer.pk, "confirmed", ts, 2000, 10),
        _order(reporting_warehouse.pk, reporting_second_customer.pk, "cancelled", ts, 500, 1),
    ]
    override_provider("sales", "get_orders", lambda scope, **kw: orders)
    count = daily_sales_aggregate.upsert_for_tenant(scope, day, actor=scope.actor)
    assert count == 2
    confirmed_row = DailySalesAggregate.objects.for_scope(scope).get(snapshot_date=day, status="confirmed")
    assert confirmed_row.order_count == 2
    assert confirmed_row.quantity_ordered == 15
    assert float(confirmed_row.gross_value) == 3000


def test_upsert_is_idempotent(scope, reporting_warehouse, reporting_customer, override_provider):
    day = date(2026, 1, 15)
    ts = datetime(2026, 1, 15, 10, 0, tzinfo=dt_timezone.utc)
    orders = [_order(reporting_warehouse.pk, reporting_customer.pk, "confirmed", ts, 1000, 5)]
    override_provider("sales", "get_orders", lambda scope, **kw: orders)
    daily_sales_aggregate.upsert_for_tenant(scope, day, actor=scope.actor)
    daily_sales_aggregate.upsert_for_tenant(scope, day, actor=scope.actor)
    assert DailySalesAggregate.objects.for_scope(scope).filter(snapshot_date=day).count() == 1