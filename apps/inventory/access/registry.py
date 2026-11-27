from apps.accounts.access.registry import ResourceDefinition, ResourceRegistry, ResourceType

__all__ = ["ResourceDefinition", "ResourceRegistry", "ResourceType", "InventoryResourceType", "INVENTORY_RESOURCES", "register_inventory_resources"]


class InventoryResourceType(str):
    STOCK_MOVEMENT = "inventory.stock_movement"
    STOCK_BALANCE = "inventory.stock_balance"
    STOCK_RESERVATION = "inventory.stock_reservation"
    STOCK_TRANSFER = "inventory.stock_transfer"
    STOCK_TRANSFER_LINE = "inventory.stock_transfer_line"
    STOCK_ADJUSTMENT = "inventory.stock_adjustment"
    STOCK_ADJUSTMENT_LINE = "inventory.stock_adjustment_line"
    STOCK_COUNT = "inventory.stock_count"
    STOCK_COUNT_LINE = "inventory.stock_count_line"
    MOVEMENT_REFERENCE = "inventory.movement_reference"
    STOCK_MOVEMENT_REASON = "inventory.stock_movement_reason"


INVENTORY_RESOURCES = (
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_MOVEMENT, tenant_scoped=True, owner_scoped=False, soft_deleted=False, audited=True, description="Append-only stock ledger entry"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_BALANCE, tenant_scoped=True, owner_scoped=False, soft_deleted=False, audited=True, description="Stock balance projection"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_RESERVATION, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Stock reservation"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_TRANSFER, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Inter-warehouse transfer"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_TRANSFER_LINE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Transfer line"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_ADJUSTMENT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Stock adjustment"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_ADJUSTMENT_LINE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Adjustment line"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_COUNT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Stock count session"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_COUNT_LINE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Stock count line"),
    ResourceDefinition(resource_type=InventoryResourceType.MOVEMENT_REFERENCE, tenant_scoped=True, owner_scoped=False, soft_deleted=False, audited=True, description="Idempotency claim reference"),
    ResourceDefinition(resource_type=InventoryResourceType.STOCK_MOVEMENT_REASON, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Tenant-customizable stock movement reason"),
)


def register_inventory_resources():
    for definition in INVENTORY_RESOURCES:
        ResourceRegistry.register(definition)