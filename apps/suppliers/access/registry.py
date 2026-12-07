# apps/suppliers/access/registry.py

from apps.accounts.access.registry import ResourceDefinition, ResourceRegistry, ResourceType

__all__ = ["ResourceDefinition", "ResourceRegistry", "ResourceType", "SupplierResourceType", "SUPPLIER_RESOURCES", "register_supplier_resources"]


class SupplierResourceType(str):
    SUPPLIER = "supplier.supplier"
    SUPPLIER_CONTACT = "supplier.supplier_contact"
    SUPPLIER_ADDRESS = "supplier.supplier_address"
    SUPPLIER_DOCUMENT = "supplier.supplier_document"
    SUPPLIER_CATEGORY = "supplier.supplier_category"
    SUPPLIER_BANK_ACCOUNT = "supplier.supplier_bank_account"
    SUPPLIER_NOTE = "supplier.supplier_note"
    SUPPLIER_SETTING = "supplier.supplier_setting"
    SUPPLIER_QUOTA = "supplier.supplier_quota"


SUPPLIER_RESOURCES = (
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Tenant supplier record"),
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER_CONTACT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Supplier contact record"),
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER_ADDRESS, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Supplier address record"),
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER_DOCUMENT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Supplier document record"),
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER_CATEGORY, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Supplier category record"),
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER_BANK_ACCOUNT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Supplier bank account record"),
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER_NOTE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Supplier note record"),
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER_SETTING, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Per-tenant supplier setting"),
    ResourceDefinition(resource_type=SupplierResourceType.SUPPLIER_QUOTA, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Per-tenant supplier quota"),
)


def register_supplier_resources():
    for definition in SUPPLIER_RESOURCES:
        ResourceRegistry.register(definition)