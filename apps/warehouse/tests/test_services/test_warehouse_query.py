import pytest


pytestmark = pytest.mark.django_db


def test_get_warehouse(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseQueryService
    w = WarehouseQueryService.get(actor, tenant=warehouse.tenant, warehouse_id=warehouse.pk)
    assert w.pk == warehouse.pk


def test_get_missing_warehouse_raises(actor, tenant):
    from apps.warehouse.services.warehouse import WarehouseQueryService
    from apps.warehouse.exceptions import WarehouseNotFoundError
    with pytest.raises(WarehouseNotFoundError):
        WarehouseQueryService.get(actor, tenant=tenant, warehouse_id="00000000-0000-0000-0000-000000000000")


def test_list_scoped_by_tenant(actor, tenant, warehouse, other_warehouse):
    from apps.warehouse.services.warehouse import WarehouseQueryService
    qs = WarehouseQueryService.list(actor, tenant=tenant)
    ids = list(qs.values_list("pk", flat=True))
    assert warehouse.pk in ids
    assert other_warehouse.pk not in ids


def test_count_by_status(tenant, warehouse):
    from apps.warehouse.services.warehouse import WarehouseQueryService
    counts = WarehouseQueryService.count_by_status(tenant)
    assert counts.get("active", 0) >= 1