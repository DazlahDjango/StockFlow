from rest_framework import status

from apps.common.api.exception_registry import register_exception_map
from apps.warehouse.exceptions import (
    CapacityConflictError,
    CapacityExceededError,
    CapacityNotFoundError,
    LocationArchivedError,
    LocationConflictError,
    LocationHierarchyError,
    LocationNotFoundError,
    LocationParentInvalidError,
    LocationSlugConflictError,
    SettingsConflictError,
    SettingsNotFoundError,
    WarehouseAlreadyDefaultError,
    WarehouseArchivedError,
    WarehouseAssignmentConflictError,
    WarehouseAssignmentNotFoundError,
    WarehouseCodeConflictError,
    WarehouseDomainError,
    WarehouseInactiveError,
    WarehouseNotFoundError,
    WarehousePermissionDenied,
    WarehouseScopeDenied,
    WarehouseSlugConflictError,
    WarehouseStateTransitionError,
    WarehouseSuspendedError,
)

__all__ = ["register_warehouse_exceptions", "WAREHOUSE_EXCEPTION_MAP"]


WAREHOUSE_EXCEPTION_MAP = {
    WarehousePermissionDenied: status.HTTP_403_FORBIDDEN,
    WarehouseScopeDenied: status.HTTP_403_FORBIDDEN,
    WarehouseNotFoundError: status.HTTP_404_NOT_FOUND,
    LocationNotFoundError: status.HTTP_404_NOT_FOUND,
    SettingsNotFoundError: status.HTTP_404_NOT_FOUND,
    WarehouseAssignmentNotFoundError: status.HTTP_404_NOT_FOUND,
    CapacityNotFoundError: status.HTTP_404_NOT_FOUND,
    WarehouseCodeConflictError: status.HTTP_409_CONFLICT,
    WarehouseSlugConflictError: status.HTTP_409_CONFLICT,
    LocationSlugConflictError: status.HTTP_409_CONFLICT,
    LocationConflictError: status.HTTP_409_CONFLICT,
    SettingsConflictError: status.HTTP_409_CONFLICT,
    WarehouseAssignmentConflictError: status.HTTP_409_CONFLICT,
    CapacityConflictError: status.HTTP_409_CONFLICT,
    CapacityExceededError: status.HTTP_409_CONFLICT,
    WarehouseAlreadyDefaultError: status.HTTP_409_CONFLICT,
    WarehouseStateTransitionError: status.HTTP_409_CONFLICT,
    LocationHierarchyError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    LocationParentInvalidError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    LocationArchivedError: status.HTTP_409_CONFLICT,
    WarehouseInactiveError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    WarehouseSuspendedError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    WarehouseArchivedError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    WarehouseDomainError: status.HTTP_400_BAD_REQUEST,
}


def register_warehouse_exceptions():
    register_exception_map(WAREHOUSE_EXCEPTION_MAP)