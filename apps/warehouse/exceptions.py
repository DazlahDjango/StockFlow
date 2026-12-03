from apps.common.exceptions import BusinessRuleViolation, ConflictError, DomainError, InvalidStateTransition, PermissionDeniedError, ResourceNotFound

__all__ = [
    "CapacityConflictError",
    "CapacityExceededError",
    "CapacityNotFoundError",
    "LocationArchivedError",
    "LocationConflictError",
    "LocationHierarchyError",
    "LocationNotFoundError",
    "LocationParentInvalidError",
    "LocationSlugConflictError",
    "SettingsConflictError",
    "SettingsNotFoundError",
    "WarehouseAlreadyDefaultError",
    "WarehouseArchivedError",
    "WarehouseAssignmentConflictError",
    "WarehouseAssignmentNotFoundError",
    "WarehouseCodeConflictError",
    "WarehouseDomainError",
    "WarehouseInactiveError",
    "WarehouseNotFoundError",
    "WarehousePermissionDenied",
    "WarehouseScopeDenied",
    "WarehouseSlugConflictError",
    "WarehouseStateTransitionError",
    "WarehouseSuspendedError",
]


class WarehouseDomainError(DomainError):
    code = "warehouse_domain_error"
    default_message = "Warehouse domain error."


class WarehousePermissionDenied(WarehouseDomainError, PermissionDeniedError):
    code = "warehouse_permission_denied"
    default_message = "You do not have permission to perform this warehouse action."


class WarehouseScopeDenied(WarehousePermissionDenied):
    code = "warehouse_scope_denied"
    default_message = "You are not assigned to the target warehouse."


class WarehouseNotFoundError(WarehouseDomainError, ResourceNotFound):
    code = "warehouse_not_found"
    default_message = "Warehouse not found."


class WarehouseCodeConflictError(WarehouseDomainError, ConflictError):
    code = "warehouse_code_conflict"
    default_message = "A warehouse with this code already exists for this tenant."


class WarehouseSlugConflictError(WarehouseDomainError, ConflictError):
    code = "warehouse_slug_conflict"
    default_message = "A warehouse with this slug already exists for this tenant."


class WarehouseAlreadyDefaultError(WarehouseDomainError, ConflictError):
    code = "warehouse_already_default"
    default_message = "This warehouse is already the tenant default."


class WarehouseStateTransitionError(WarehouseDomainError, InvalidStateTransition):
    code = "warehouse_state_transition_invalid"
    default_message = "Invalid warehouse state transition."


class WarehouseInactiveError(WarehouseDomainError, BusinessRuleViolation):
    code = "warehouse_inactive"
    default_message = "Warehouse is not active."


class WarehouseSuspendedError(WarehouseDomainError, BusinessRuleViolation):
    code = "warehouse_suspended"
    default_message = "Warehouse is suspended."


class WarehouseArchivedError(WarehouseDomainError, BusinessRuleViolation):
    code = "warehouse_archived"
    default_message = "Warehouse is archived."


class LocationNotFoundError(WarehouseDomainError, ResourceNotFound):
    code = "location_not_found"
    default_message = "Location not found."


class LocationConflictError(WarehouseDomainError, ConflictError):
    code = "location_conflict"
    default_message = "Location conflicts with an existing record."


class LocationSlugConflictError(WarehouseDomainError, ConflictError):
    code = "location_slug_conflict"
    default_message = "A location with this slug already exists for this warehouse."


class LocationHierarchyError(WarehouseDomainError, BusinessRuleViolation):
    code = "location_hierarchy_invalid"
    default_message = "Invalid location hierarchy operation."


class LocationParentInvalidError(LocationHierarchyError):
    code = "location_parent_invalid"
    default_message = "Parent location is invalid for this operation."


class LocationArchivedError(WarehouseDomainError, BusinessRuleViolation):
    code = "location_archived"
    default_message = "Location is archived."


class SettingsNotFoundError(WarehouseDomainError, ResourceNotFound):
    code = "warehouse_settings_not_found"
    default_message = "Warehouse settings not found."


class SettingsConflictError(WarehouseDomainError, ConflictError):
    code = "warehouse_settings_conflict"
    default_message = "Warehouse settings conflict with an existing record."


class WarehouseAssignmentNotFoundError(WarehouseDomainError, ResourceNotFound):
    code = "warehouse_assignment_not_found"
    default_message = "Warehouse assignment not found."


class WarehouseAssignmentConflictError(WarehouseDomainError, ConflictError):
    code = "warehouse_assignment_conflict"
    default_message = "User already has an active assignment for this warehouse."


class CapacityNotFoundError(WarehouseDomainError, ResourceNotFound):
    code = "capacity_not_found"
    default_message = "Capacity record not found."


class CapacityConflictError(WarehouseDomainError, ConflictError):
    code = "capacity_conflict"
    default_message = "Capacity record conflicts with an existing record."


class CapacityExceededError(WarehouseDomainError, ConflictError):
    code = "capacity_exceeded"
    default_message = "Capacity limit would be exceeded."