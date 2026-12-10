import pytest


pytestmark = pytest.mark.django_db


def test_compute_path_root():
    from apps.warehouse.services.location.hierarchy import LocationHierarchyService
    assert LocationHierarchyService.compute_path(parent=None, code="ABC") == "ABC"


def test_compute_path_child(location):
    from apps.warehouse.services.location.hierarchy import LocationHierarchyService
    assert LocationHierarchyService.compute_path(parent=location, code="CHILD") == f"{location.path}/CHILD"


def test_compute_depth_root():
    from apps.warehouse.services.location.hierarchy import LocationHierarchyService
    assert LocationHierarchyService.compute_depth(parent=None) == 0


def test_assert_valid_parent_cross_warehouse_raises(warehouse, location, other_warehouse):
    from apps.warehouse.services.location.hierarchy import LocationHierarchyService
    from apps.warehouse.exceptions import LocationParentInvalidError
    with pytest.raises(LocationParentInvalidError):
        LocationHierarchyService.assert_valid_parent(warehouse=other_warehouse, parent=location)


def test_assert_valid_parent_self_raises(location):
    from apps.warehouse.services.location.hierarchy import LocationHierarchyService
    from apps.warehouse.exceptions import LocationParentInvalidError
    with pytest.raises(LocationParentInvalidError):
        LocationHierarchyService.assert_valid_parent(warehouse=location.warehouse, parent=location, child=location)


def test_assert_valid_parent_cycle_raises(location, child_location):
    from apps.warehouse.services.location.hierarchy import LocationHierarchyService
    from apps.warehouse.exceptions import LocationHierarchyError
    with pytest.raises(LocationHierarchyError):
        LocationHierarchyService.assert_valid_parent(warehouse=location.warehouse, parent=child_location, child=location)