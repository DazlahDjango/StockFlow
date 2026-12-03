from rest_framework.routers import DefaultRouter
from apps.catalog.api.views import (
    CategoryViewSet,
    ProductAttributeViewSet,
    ProductAttributeValueViewSet,
    ProductImageViewSet,
    ProductVariantViewSet,
    ProductViewSet,
    UnitOfMeasureViewSet,
)

__all__ = ["catalog_router", "catalog_urlpatterns"]

catalog_router = DefaultRouter(trailing_slash=True)
catalog_router.register(r"categories", CategoryViewSet, basename="catalog-category")
catalog_router.register(r"units-of-measure", UnitOfMeasureViewSet, basename="catalog-uom")
catalog_router.register(r"products", ProductViewSet, basename="catalog-product")
catalog_router.register(r"product-attributes", ProductAttributeViewSet, basename="catalog-product-attribute")
catalog_router.register(r"product-attribute-values", ProductAttributeValueViewSet, basename="catalog-product-attribute-value")
catalog_router.register(r"product-variants", ProductVariantViewSet, basename="catalog-product-variant")
catalog_router.register(r"product-images", ProductImageViewSet, basename="catalog-product-image")

catalog_urlpatterns = catalog_router.urls