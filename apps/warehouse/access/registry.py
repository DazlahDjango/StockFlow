from apps.accounts.access.registry import ResourceDefinition, ResourceRegistry, ResourceType

__all__ = ["ResourceDefinition", "ResourceRegistry", "ResourceType", "WarehouseResourceType", "WAREHOUSE_RESOURCES", "register_warehouse_resources"]


class WarehouseResourceType(str):
    WAREHOUSE = "warehouse.warehouse"
    WAREHOUSE_SETTINGS = "warehouse.warehouse_settings"
    LOCATION = "warehouse.location"
    USER_ASSIGNMENT = "warehouse.user_assignment"
    CAPACITY = "warehouse.capacity"


WAREHOUSE_RESOURCES = (
    ResourceDefinition(resource_type=WarehouseResourceType.WAREHOUSE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Tenant warehouse"),
    ResourceDefinition(resource_type=WarehouseResourceType.WAREHOUSE_SETTINGS, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Per-warehouse settings"),
    ResourceDefinition(resource_type=WarehouseResourceType.LOCATION, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Warehouse location node"),
    ResourceDefinition(resource_type=WarehouseResourceType.USER_ASSIGNMENT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="User to warehouse assignment"),
    ResourceDefinition(resource_type=WarehouseResourceType.CAPACITY, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Warehouse / location capacity record"),
)


def register_warehouse_resources():
    for definition in WAREHOUSE_RESOURCES:
        ResourceRegistry.register(definition)