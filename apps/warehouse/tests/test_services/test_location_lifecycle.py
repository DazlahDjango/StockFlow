import pytest


pytestmark = pytest.mark.django_db


def test_create_location_root(actor, warehouse):
    from apps.warehouse.services.location import LocationLifecycleService
    loc = LocationLifecycleService.create(actor, warehouse=warehouse, name="Root", code="ROOT-NEW")
    assert loc.depth == 0
    assert loc.path == "ROOT-NEW"


def test_create_location_child(actor, warehouse, location):
    from apps.warehouse.services.location import LocationLifecycleService
    loc = LocationLifecycleService.create(actor, warehouse=warehouse, name="Child", code="CHILD-NEW", parent=location)
    assert loc.depth == 1
    assert loc.path == f"{location.path}/CHILD-NEW"


def test_create_location_inactive_warehouse_raises(actor, warehouse):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.exceptions import WarehouseInactiveError
    WarehouseLifecycleService.suspend(actor, warehouse=warehouse)
    with pytest.raises(WarehouseInactiveError):
        LocationLifecycleService.create(actor, warehouse=warehouse, name="X", code="X1")


def test_create_location_duplicate_code_raises(actor, warehouse, location):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.warehouse.exceptions import LocationConflictError
    with pytest.raises(LocationConflictError):
        LocationLifecycleService.create(actor, warehouse=warehouse, name="Dup", code=location.code)


def test_move_location(actor, location, child_location):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.warehouse.models import Location
    new_parent = Location.objects.create(
        tenant=location.tenant,
        warehouse=location.warehouse,
        code="NEWP",
        slug="newp",
        name="New Parent",
        path="NEWP",
        depth=0,
    )
    moved = LocationLifecycleService.move(actor, location=child_location, new_parent=new_parent)
    assert moved.parent_id == new_parent.pk
    assert moved.path == f"NEWP/{child_location.code}"


def test_move_location_under_descendant_raises(actor, location, child_location):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.warehouse.exceptions import LocationHierarchyError
    with pytest.raises(LocationHierarchyError):
        LocationLifecycleService.move(actor, location=location, new_parent=child_location)


def test_archive_with_children_raises(actor, location, child_location):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.common.exceptions import DomainError
    with pytest.raises(DomainError):
        LocationLifecycleService.archive(actor, location=location)


def test_soft_delete_with_children_raises(actor, location, child_location):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.common.exceptions import DomainError
    with pytest.raises(DomainError):
        LocationLifecycleService.soft_delete(actor, location=location)


def test_set_default_receiving(actor, location):
    from apps.warehouse.services.location import LocationLifecycleService
    loc = LocationLifecycleService.set_default(actor, location=location, flag="is_default_receiving")
    assert loc.is_default_receiving is True


def test_set_default_demotes_previous(actor, warehouse, location):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.warehouse.models import Location
    second = Location.objects.create(
        tenant=warehouse.tenant,
        warehouse=warehouse,
        code="LOC-SECOND",
        slug="loc-second",
        name="Second",
        path="LOC-SECOND",
        depth=0,
    )
    LocationLifecycleService.set_default(actor, location=location, flag="is_default_receiving")
    LocationLifecycleService.set_default(actor, location=second, flag="is_default_receiving")
    location.refresh_from_db()
    second.refresh_from_db()
    assert location.is_default_receiving is False
    assert second.is_default_receiving is True