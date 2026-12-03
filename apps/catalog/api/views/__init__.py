# apps/catalog/api/views/__init__.py

from apps.catalog.api.views.category import CategoryViewSet
from apps.catalog.api.views.unit_of_measure import UnitOfMeasureViewSet
from apps.catalog.api.views.product import ProductViewSet
from apps.catalog.api.views.product_attribute import ProductAttributeViewSet, ProductAttributeValueViewSet
from apps.catalog.api.views.product_variant import ProductVariantViewSet
from apps.catalog.api.views.product_image import ProductImageViewSet

__all__ = [
    "CategoryViewSet",
    "UnitOfMeasureViewSet",
    "ProductViewSet",
    "ProductAttributeViewSet",
    "ProductAttributeValueViewSet",
    "ProductVariantViewSet",
    "ProductImageViewSet",
]