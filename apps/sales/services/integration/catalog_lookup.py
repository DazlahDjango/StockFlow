# apps/sales/services/integration/catalog_lookup.py

from apps.catalog.models import Product, ProductVariant, UnitOfMeasure
from apps.sales.exceptions import CatalogIntegrationError

__all__ = ["CatalogLookupIntegration"]


class CatalogLookupIntegration:
    @staticmethod
    def resolve_product(*, tenant_id, product_id):
        if not product_id:
            return None
        try:
            return Product.objects.for_tenant(tenant_id).active().filter(pk=product_id).first()
        except Exception as exc:
            raise CatalogIntegrationError("Failed to resolve product.", details={"reason": str(exc)}) from exc

    @staticmethod
    def resolve_product_by_sku(*, tenant_id, sku):
        if not sku:
            return None
        try:
            return Product.objects.for_tenant(tenant_id).active().filter(sku=sku).first()
        except Exception as exc:
            raise CatalogIntegrationError("Failed to resolve product by SKU.", details={"reason": str(exc)}) from exc

    @staticmethod
    def resolve_variant(*, tenant_id, variant_id):
        if not variant_id:
            return None
        try:
            return ProductVariant.objects.for_tenant(tenant_id).active().filter(pk=variant_id).first()
        except Exception as exc:
            raise CatalogIntegrationError("Failed to resolve product variant.", details={"reason": str(exc)}) from exc

    @staticmethod
    def resolve_uom(*, tenant_id, uom_id):
        if not uom_id:
            return None
        try:
            return UnitOfMeasure.objects.for_tenant(tenant_id).active().filter(pk=uom_id).first()
        except Exception as exc:
            raise CatalogIntegrationError("Failed to resolve unit of measure.", details={"reason": str(exc)}) from exc

    @staticmethod
    def ensure_product_purchasable(*, tenant_id, product_id):
        product = CatalogLookupIntegration.resolve_product(tenant_id=tenant_id, product_id=product_id)
        if product is None:
            raise CatalogIntegrationError("Product not found.", details={"product_id": str(product_id)})
        if hasattr(product, "is_sellable") and not product.is_sellable:
            raise CatalogIntegrationError("Product is not sellable.", details={"product_id": str(product.pk)})
        return product

    @staticmethod
    def ensure_stock_tracked(*, tenant_id, product_id):
        product = CatalogLookupIntegration.resolve_product(tenant_id=tenant_id, product_id=product_id)
        if product is None:
            raise CatalogIntegrationError("Product not found.", details={"product_id": str(product_id)})
        if hasattr(product, "is_stock_tracked") and not product.is_stock_tracked:
            raise CatalogIntegrationError("Product is not stock tracked.", details={"product_id": str(product.pk)})
        return product