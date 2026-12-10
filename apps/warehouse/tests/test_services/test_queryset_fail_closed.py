import pytest


pytestmark = pytest.mark.django_db


def test_warehouse_for_tenant_none_returns_empty():
    from apps.warehouse.models import Warehouse
    assert Warehouse.objects.for_tenant(None).count() == 0


def test_warehouse_for_tenant_id_none_returns_empty():
    from apps.warehouse.models import Warehouse
    assert Warehouse.objects.for_tenant_id(None).count() == 0


def test_location_for_warehouse_none_returns_empty():
    from apps.warehouse.models import Location
    assert Location.objects.for_warehouse(None).count() == 0


def test_assignment_for_user_none_returns_empty():
    from apps.warehouse.models import UserWarehouseAssignment
    assert UserWarehouseAssignment.objects.for_user(None).count() == 0


def test_capacity_for_location_none_returns_empty():
    from apps.warehouse.models import WarehouseCapacity
    assert WarehouseCapacity.objects.for_location(None).count() == 0


def test_warehouse_for_tenant_isolates(warehouse, other_warehouse):
    from apps.warehouse.models import Warehouse
    qs = Warehouse.objects.for_tenant(warehouse.tenant)
    ids = list(qs.values_list("pk", flat=True))
    assert warehouse.pk in ids
    assert other_warehouse.pk not in ids