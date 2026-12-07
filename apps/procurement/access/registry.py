from apps.accounts.access.registry import ResourceDefinition, ResourceRegistry

__all__ = ["ProcurementResourceType", "PROCUREMENT_RESOURCES", "register_procurement_resources"]


class ProcurementResourceType(str):
    PURCHASE_REQUEST = "procurement.purchase_request"
    PURCHASE_REQUEST_LINE = "procurement.purchase_request_line"
    PURCHASE_ORDER = "procurement.purchase_order"
    PURCHASE_ORDER_LINE = "procurement.purchase_order_line"
    APPROVAL = "procurement.approval"
    GOODS_RECEIPT = "procurement.goods_receipt"
    GOODS_RECEIPT_LINE = "procurement.goods_receipt_line"
    SEQUENCE = "procurement.sequence"
    SUPPLIER_ORDER_REFERENCE = "procurement.supplier_order_reference"
    SETTINGS = "procurement.settings"


PROCUREMENT_RESOURCES = (
    ResourceDefinition(resource_type=ProcurementResourceType.PURCHASE_REQUEST, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Tenant purchase request"),
    ResourceDefinition(resource_type=ProcurementResourceType.PURCHASE_REQUEST_LINE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Purchase request line item"),
    ResourceDefinition(resource_type=ProcurementResourceType.PURCHASE_ORDER, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Tenant purchase order"),
    ResourceDefinition(resource_type=ProcurementResourceType.PURCHASE_ORDER_LINE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Purchase order line item"),
    ResourceDefinition(resource_type=ProcurementResourceType.APPROVAL, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Procurement approval record"),
    ResourceDefinition(resource_type=ProcurementResourceType.GOODS_RECEIPT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Goods receipt record"),
    ResourceDefinition(resource_type=ProcurementResourceType.GOODS_RECEIPT_LINE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Goods receipt line item"),
    ResourceDefinition(resource_type=ProcurementResourceType.SEQUENCE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Tenant procurement sequence"),
    ResourceDefinition(resource_type=ProcurementResourceType.SUPPLIER_ORDER_REFERENCE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Supplier-facing purchase order reference"),
    ResourceDefinition(resource_type=ProcurementResourceType.SETTINGS, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Per-tenant procurement settings"),
)


def register_procurement_resources():
    for definition in PROCUREMENT_RESOURCES:
        ResourceRegistry.register(definition)