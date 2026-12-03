from apps.warehouse.exceptions import LocationHierarchyError, LocationParentInvalidError, WarehouseNotFoundError
from apps.warehouse.models import Location, Warehouse
from apps.warehouse.constants import LOCATION_MAX_DEPTH, LOCATION_PATH_SEPARATOR


class LocationHierarchyService:
    @staticmethod
    def compute_path(*, parent, code):
        if parent is None:
            return code.upper()
        return f"{parent.path}{LOCATION_PATH_SEPARATOR}{code.upper()}"

    @staticmethod
    def compute_depth(*, parent):
        if parent is None:
            return 0
        return parent.depth + 1

    @staticmethod
    def assert_valid_parent(*, warehouse, parent, child=None):
        if parent is None:
            return
        if parent.warehouse_id != warehouse.pk:
            raise LocationParentInvalidError("Parent location belongs to a different warehouse.", details={"parent_id": str(parent.pk), "warehouse_id": str(warehouse.pk)})
        if parent.is_deleted:
            raise LocationParentInvalidError("Parent location is deleted.", details={"parent_id": str(parent.pk)})
        proposed_depth = parent.depth + 1
        if proposed_depth > LOCATION_MAX_DEPTH:
            raise LocationHierarchyError("Maximum location depth exceeded.", details={"max_depth": LOCATION_MAX_DEPTH, "proposed_depth": proposed_depth})
        if child is not None and child.pk is not None:
            if parent.pk == child.pk:
                raise LocationParentInvalidError("A location cannot be its own parent.", details={"location_id": str(child.pk)})
            if parent.path.startswith(f"{child.path}{LOCATION_PATH_SEPARATOR}") or parent.path == child.path:
                raise LocationHierarchyError("Cannot move a location under one of its descendants.", details={"location_id": str(child.pk), "parent_id": str(parent.pk)})

    @staticmethod
    def recompute_subtree(*, root, new_parent, actor):
        new_path = LocationHierarchyService.compute_path(parent=new_parent, code=root.code)
        new_depth = LocationHierarchyService.compute_depth(parent=new_parent)
        old_path = root.path
        root.parent = new_parent
        root.path = new_path
        root.depth = new_depth
        root.updated_by = actor.user
        root.save(update_fields=["parent", "path", "depth", "updated_by", "updated_at"])
        descendants = Location.all_objects.filter(warehouse=root.warehouse, path__startswith=f"{old_path}{LOCATION_PATH_SEPARATOR}")
        for desc in descendants.order_by("depth"):
            suffix = desc.path[len(old_path):]
            desc.path = f"{new_path}{suffix}"
            desc.depth = desc.path.count(LOCATION_PATH_SEPARATOR)
            desc.updated_by = actor.user
            desc.save(update_fields=["path", "depth", "updated_by", "updated_at"])