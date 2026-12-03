# apps/catalog/querysets/product_variant.py

from django.db.models import Q

from apps.catalog.querysets.base import CatalogTenantQuerySet


class ProductVariantQuerySet(CatalogTenantQuerySet):
    def by_sku(self, sku):
        if not sku:
            return self.none()
        return self.filter(sku=sku)

    def by_barcode(self, barcode):
        if not barcode:
            return self.none()
        return self.filter(barcode=barcode)

    def for_product(self, product):
        if product is None:
            return self.none()
        product_id = product.pk if hasattr(product, "pk") else product
        return self.filter(product_id=product_id)

    def active_variants(self):
        return self.filter(is_deleted=False, status="active")

    def default_variants(self):
        return self.filter(is_deleted=False, is_default=True)

    def stock_tracked(self):
        return self.filter(is_stock_tracked=True)

    def by_status(self, status):
        if not status:
            return self
        return self.filter(status=status)

    def search(self, term):
        if not term:
            return self
        term = term.strip()
        if not term:
            return self
        return self.filter(
            Q(name__icontains=term)
            | Q(sku__icontains=term)
            | Q(barcode__icontains=term)
            | Q(product__name__icontains=term)
        )

    def ordered(self):
        return self.order_by("product_id", "display_order", "name", "id")