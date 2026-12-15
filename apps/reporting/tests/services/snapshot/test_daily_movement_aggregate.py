# apps/reporting/tests/services/snapshot/test_daily_movement_aggregate.py
from datetime import date, datetime, timezone as dt_timezone

import pytest

from apps.reporting.models import DailyMovementAggregate
from apps.reporting.services.snapshot import daily_movement_aggregate

__all__ = []


def _movement(warehouse_id, product_id, quantity, direction, occurred_at, reason_id=None):
    from types import SimpleNamespace
    return SimpleNamespace(
        warehouse_id=warehouse_id,
        product_id=product_id,
        reason_id=reason_id,
        quantity=quantity,
        direction=direction,
        occurred_at=occurred_at,
    )


def test_upsert_aggregates_directions(scope, reporting_warehouse, reporting_product, reporting_reason, override_provider):
    day = date(2026, 1, 15)
    ts = datetime(2026, 1, 15, 12, 0, tzinfo=dt_timezone.utc)
    movements = [
        _movement(reporting_warehouse.pk, reporting_product.pk, 10, "in", ts, reason_id=reporting_reason.pk),
        _movement(reporting_warehouse.pk, reporting_product.pk, 4, "out", ts, reason_id=reporting_reason.pk),
        _movement(reporting_warehouse.pk, reporting_product.pk, 5, "in", ts, reason_id=reporting_reason.pk),
    ]
    override_provider("inventory", "get_movements", lambda scope, **kw: movements)
    count = daily_movement_aggregate.upsert_for_tenant(scope, day, actor=scope.actor)
    assert count == 1
    row = DailyMovementAggregate.objects.for_scope(scope).get(snapshot_date=day)
    assert row.stock_in == 15
    assert row.stock_out == 4
    assert row.net_change == 11
    assert row.movement_count == 3


def test_upsert_filters_to_snapshot_date(scope, reporting_warehouse, reporting_product, override_provider):
    day = date(2026, 1, 15)
    other_day = date(2026, 1, 14)
    ts_day = datetime(2026, 1, 15, 12, 0, tzinfo=dt_timezone.utc)
    ts_other = datetime(2026, 1, 14, 12, 0, tzinfo=dt_timezone.utc)
    movements = [
        _movement(reporting_warehouse.pk, reporting_product.pk, 10, "in", ts_day),
        _movement(reporting_warehouse.pk, reporting_product.pk, 99, "in", ts_other),
    ]
    override_provider("inventory", "get_movements", lambda scope, **kw: movements)
    count = daily_movement_aggregate.upsert_for_tenant(scope, day, actor=scope.actor)
    assert count == 1
    row = DailyMovementAggregate.objects.for_scope(scope).get(snapshot_date=day)
    assert row.stock_in == 10


def test_upsert_separates_by_reason(
    scope, reporting_warehouse, reporting_product, reporting_reason, reporting_second_reason, override_provider
):
    day = date(2026, 1, 15)
    ts = datetime(2026, 1, 15, 12, 0, tzinfo=dt_timezone.utc)
    movements = [
        _movement(reporting_warehouse.pk, reporting_product.pk, 10, "in", ts, reason_id=reporting_reason.pk),
        _movement(reporting_warehouse.pk, reporting_product.pk, 20, "in", ts, reason_id=reporting_second_reason.pk),
    ]
    override_provider("inventory", "get_movements", lambda scope, **kw: movements)
    count = daily_movement_aggregate.upsert_for_tenant(scope, day, actor=scope.actor)
    assert count == 2
    assert DailyMovementAggregate.objects.for_scope(scope).filter(snapshot_date=day).count() == 2


def test_upsert_empty_movements_returns_zero(scope, override_provider):
    override_provider("inventory", "get_movements", lambda scope, **kw: [])
    count = daily_movement_aggregate.upsert_for_tenant(scope, date(2026, 1, 15), actor=scope.actor)
    assert count == 0