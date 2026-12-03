# apps/catalog/managers/__init__.py

from apps.catalog.managers.base import CatalogManager, CatalogSoftDeleteManager, CatalogTenantManager
from apps.catalog.managers.category import CategoryManager
from apps.catalog.managers.unit_of_measure import UnitOfMeasureManager
from apps.catalog.managers.product import ProductManager
from apps.catalog.managers.product_attribute import ProductAttributeManager, ProductAttributeValueManager
from apps.catalog.managers.product_variant import ProductVariantManager
from apps.catalog.managers.product_image import ProductImageManager

__all__ = [
    "CatalogManager",
    "CatalogSoftDeleteManager",
    "CatalogTenantManager",
    "CategoryManager",
    "UnitOfMeasureManager",
    "ProductManager",
    "ProductAttributeManager",
    "ProductAttributeValueManager",
    "ProductVariantManager",
    "ProductImageManager",
]