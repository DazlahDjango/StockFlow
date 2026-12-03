# apps/catalog/access/registry.py

from apps.accounts.access.registry import ResourceDefinition, ResourceRegistry, ResourceType

__all__ = ["ResourceDefinition", "ResourceRegistry", "ResourceType", "CatalogResourceType", "CATALOG_RESOURCES", "register_catalog_resources"]


class CatalogResourceType(str):
    CATEGORY = "catalog.category"
    UNIT_OF_MEASURE = "catalog.unit_of_measure"
    PRODUCT = "catalog.product"
    PRODUCT_ATTRIBUTE = "catalog.product_attribute"
    PRODUCT_ATTRIBUTE_VALUE = "catalog.product_attribute_value"
    PRODUCT_VARIANT = "catalog.product_variant"
    PRODUCT_IMAGE = "catalog.product_image"


CATALOG_RESOURCES = (
    ResourceDefinition(resource_type=CatalogResourceType.CATEGORY, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Product category node"),
    ResourceDefinition(resource_type=CatalogResourceType.UNIT_OF_MEASURE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Unit of measure"),
    ResourceDefinition(resource_type=CatalogResourceType.PRODUCT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Product master record"),
    ResourceDefinition(resource_type=CatalogResourceType.PRODUCT_ATTRIBUTE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Tenant-defined product attribute"),
    ResourceDefinition(resource_type=CatalogResourceType.PRODUCT_ATTRIBUTE_VALUE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Product or variant attribute value"),
    ResourceDefinition(resource_type=CatalogResourceType.PRODUCT_VARIANT, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Product variant (SKU layer)"),
    ResourceDefinition(resource_type=CatalogResourceType.PRODUCT_IMAGE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, audited=True, description="Product or variant image"),
)


def register_catalog_resources():
    for definition in CATALOG_RESOURCES:
        ResourceRegistry.register(definition)