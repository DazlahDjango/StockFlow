from apps.warehouse.models import Location, UserWarehouseAssignment, Warehouse, WarehouseCapacity, WarehouseSettings


def test_warehouse_factory(warehouse):
    assert warehouse.pk is not None
    assert warehouse.tenant_id is not None
    assert warehouse.is_deleted is False
    assert warehouse.status == "active"


def test_warehouse_settings_auto_provisioned(warehouse):
    settings_obj = WarehouseSettings.objects.for_warehouse(warehouse).first()
    assert settings_obj is not None
    assert settings_obj.warehouse_id == warehouse.pk


def test_location_factory(location):
    assert location.pk is not None
    assert location.warehouse_id is not None
    assert location.path == "LOC-0001"


def test_child_location_path(child_location, location):
    assert child_location.parent_id == location.pk
    assert child_location.path == f"{location.path}/{child_location.code}"
    assert child_location.depth == 1


def test_assignment_factory(assignment, warehouse, owner_user):
    assert assignment.pk is not None
    assert assignment.warehouse_id == warehouse.pk
    assert assignment.user_id == owner_user.pk
    assert assignment.status == "active"


def test_capacity_factory(capacity):
    assert capacity.pk is not None
    assert capacity.capacity == 1000
    assert capacity.used == 0


def test_two_tenants_isolated(two_tenants):
    tenant_a, tenant_b = two_tenants
    assert tenant_a.pk != tenant_b.pk
    assert Warehouse.objects.for_tenant(tenant_a).count() == 0
    assert Location.objects.for_tenant(tenant_a).count() == 0
    assert UserWarehouseAssignment.objects.for_tenant(tenant_a).count() == 0
    assert WarehouseCapacity.objects.for_tenant(tenant_a).count() == 0