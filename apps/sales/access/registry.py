# apps/sales/access/registry.py

from apps.accounts.access.registry import ResourceDefinition, ResourceRegistry, ResourceType

__all__ = ["ResourceDefinition", "ResourceRegistry", "ResourceType", "SalesResourceType", "SALES_RESOURCES", "register_sales_resources"]


class SalesResourceType:
    SALES_ORDER = "sales.sales_order"
    SALES_ORDER_LINE = "sales.sales_order_line"
    RESERVATION = "sales.reservation"
    FULFILMENT = "sales.fulfilment"
    DISPATCH = "sales.dispatch"
    CANCELLATION = "sales.cancellation"
    RETURN_ORDER = "sales.return_order"
    RETURN_ORDER_LINE = "sales.return_order_line"
    CUSTOMER = "sales.customer"
    CUSTOMER_CONTACT = "sales.customer_contact"
    SALES_POLICY = "sales.sales_policy"
    SALES_NOTE = "sales.sales_note"
    SALES_SEQUENCE = "sales.sales_sequence"


SALES_RESOURCES = (
    ResourceDefinition(resource_type=SalesResourceType.SALES_ORDER, tenant_scoped=True, owner_scoped=True, soft_deleted=True, audited=True, description="Tenant sales order"),
    ResourceDefinition(resource_type=SalesResourceType.SALES_ORDER_LINE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Sales order line item"),
    ResourceDefinition(resource_type=SalesResourceType.RESERVATION, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Stock reservation tied to a sales order"),
    ResourceDefinition(resource_type=SalesResourceType.FULFILMENT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Fulfilment execution record"),
    ResourceDefinition(resource_type=SalesResourceType.DISPATCH, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Outbound dispatch record"),
    ResourceDefinition(resource_type=SalesResourceType.CANCELLATION, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Order cancellation request"),
    ResourceDefinition(resource_type=SalesResourceType.RETURN_ORDER, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Sales return request"),
    ResourceDefinition(resource_type=SalesResourceType.RETURN_ORDER_LINE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Sales return line"),
    ResourceDefinition(resource_type=SalesResourceType.CUSTOMER, tenant_scoped=True, owner_scoped=True, soft_deleted=True, audited=True, description="Tenant customer"),
    ResourceDefinition(resource_type=SalesResourceType.CUSTOMER_CONTACT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Customer contact"),
    ResourceDefinition(resource_type=SalesResourceType.SALES_POLICY, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Tenant sales policy override"),
    ResourceDefinition(resource_type=SalesResourceType.SALES_NOTE, tenant_scoped=True, owner_scoped=True, soft_deleted=True, audited=True, description="Sales note"),
    ResourceDefinition(resource_type=SalesResourceType.SALES_SEQUENCE, tenant_scoped=True, owner_scoped=False, soft_deleted=False, audited=True, description="Tenant sales numbering sequence"),
)


def register_sales_resources():
    for definition in SALES_RESOURCES:
        ResourceRegistry.register(definition)