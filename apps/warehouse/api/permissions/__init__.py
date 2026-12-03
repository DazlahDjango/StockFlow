from apps.warehouse.api.permissions.assignment import CanAssignUsers, CanRevokeAssignment, CanSetPrimaryAssignment, CanViewAssignments
from apps.warehouse.api.permissions.base import WarehouseBasePermission, WarehouseIsAuthenticated, WarehouseScopedPermission, WarehouseTenantPermission
from apps.warehouse.api.permissions.capacity import CanManageCapacity, CanViewCapacity
from apps.warehouse.api.permissions.location import CanArchiveLocation, CanCreateLocation, CanDeleteLocation, CanMoveLocation, CanSetDefaultLocation, CanUpdateLocation, CanViewLocation
from apps.warehouse.api.permissions.scope import HasWarehouseContext, IsAssignedToTargetWarehouse
from apps.warehouse.api.permissions.settings import CanManageSettings, CanViewSettings
from apps.warehouse.api.permissions.warehouse import CanActivateWarehouse, CanArchiveWarehouse, CanCreateWarehouse, CanDeleteWarehouse, CanSetDefaultWarehouse, CanSuspendWarehouse, CanUpdateWarehouse, CanViewWarehouse

__all__ = [
    "CanActivateWarehouse",
    "CanArchiveLocation",
    "CanArchiveWarehouse",
    "CanAssignUsers",
    "CanCreateLocation",
    "CanCreateWarehouse",
    "CanDeleteLocation",
    "CanDeleteWarehouse",
    "CanManageCapacity",
    "CanManageSettings",
    "CanMoveLocation",
    "CanRevokeAssignment",
    "CanSetDefaultLocation",
    "CanSetDefaultWarehouse",
    "CanSetPrimaryAssignment",
    "CanSuspendWarehouse",
    "CanUpdateLocation",
    "CanUpdateWarehouse",
    "CanViewAssignments",
    "CanViewCapacity",
    "CanViewLocation",
    "CanViewSettings",
    "CanViewWarehouse",
    "HasWarehouseContext",
    "IsAssignedToTargetWarehouse",
    "WarehouseBasePermission",
    "WarehouseIsAuthenticated",
    "WarehouseScopedPermission",
    "WarehouseTenantPermission",
]