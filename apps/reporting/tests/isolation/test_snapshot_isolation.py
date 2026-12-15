# apps/reporting/tests/isolation/test_snapshot_isolation.py
import pytest
from datetime import date

from apps.reporting.models import (
    DailyMovementAggregate,
    DailyProcurementAggregate,
    DailySalesAggregate,
    DailyStockSnapshot,
    DailySupplierAggregate,
    DailyWarehouseAggregate,
    MovementAggregate,
    ProcurementAggregate,
    SalesAggregate,
    StockAggregate,
    SupplierAggregate,
    WarehouseAggregate,
)
from apps.reporting.tests.factories import (
    DailyMovementAggregateFactory,
    DailyProcurementAggregateFactory,
    DailySalesAggregateFactory,
    DailyStockSnapshotFactory,
    DailySupplierAggregateFactory,
    DailyWarehouseAggregateFactory,
    MovementAggregateFactory,
    ProcurementAggregateFactory,
    SalesAggregateFactory,
    StockAggregateFactory,
    SupplierAggregateFactory,
    WarehouseAggregateFactory,
)

__all__ = []


_ALL_FACTORIES = [
    ("DailyStockSnapshot", DailyStockSnapshotFactory),
    ("DailyMovementAggregate", DailyMovementAggregateFactory),
    ("DailySalesAggregate", DailySalesAggregateFactory),
    ("DailyProcurementAggregate", DailyProcurementAggregateFactory),
    ("DailySupplierAggregate", DailySupplierAggregateFactory),
    ("DailyWarehouseAggregate", DailyWarehouseAggregateFactory),
    ("StockAggregate", StockAggregateFactory),
    ("MovementAggregate", MovementAggregateFactory),
    ("SalesAggregate", SalesAggregateFactory),
    ("ProcurementAggregate", ProcurementAggregateFactory),
    ("SupplierAggregate", SupplierAggregateFactory),
    ("WarehouseAggregate", WarehouseAggregateFactory),
]


@pytest.mark.parametrize("model_name,factory", _ALL_FACTORIES)
def test_snapshot_model_tenant_scoped(model_name, factory, scope, other_scope, tenant, other_tenant):
    own = factory(tenant=tenant)
    other = factory(tenant=other_tenant)
    model = own.__class__
    own_ids = set(model.objects.for_scope(scope).values_list("pk", flat=True))
    other_ids = set(model.objects.for_scope(other_scope).values_list("pk", flat=True))
    assert own.pk in own_ids and other.pk not in own_ids
    assert other.pk in other_ids and own.pk not in other_ids


@pytest.mark.parametrize("model_name,factory", _ALL_FACTORIES)
def test_snapshot_model_for_tenant_none_returns_none(model_name, factory, db):
    factory()
    model = getattr(factory, "_meta").model
    assert model.objects.for_tenant(None).count() == 0


def test_daily_snapshot_warehouse_filter_cross_warehouse(
    scope, tenant, reporting_warehouse, reporting_second_warehouse,
):
    in_w = DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_warehouse)
    out_w = DailyStockSnapshotFactory(tenant=tenant, warehouse=reporting_second_warehouse)
    scoped = scope.with_warehouses([reporting_warehouse.pk])
    ids = set(DailyStockSnapshot.objects.for_scope(scoped).values_list("pk", flat=True))
    assert in_w.pk in ids
    assert out_w.pk not in ids