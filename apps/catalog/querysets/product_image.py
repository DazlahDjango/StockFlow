# apps/catalog/querysets/product_image.py

from apps.catalog.querysets.base import CatalogTenantQuerySet


class ProductImageQuerySet(CatalogTenantQuerySet):
    def for_product(self, product):
        if product is None:
            return self.none()
        product_id = product.pk if hasattr(product, "pk") else product
        return self.filter(product_id=product_id)

    def for_variant(self, variant):
        if variant is None:
            return self.none()
        variant_id = variant.pk if hasattr(variant, "pk") else variant
        return self.filter(variant_id=variant_id)

    def by_role(self, role):
        if not role:
            return self
        return self.filter(role=role)

    def primary_images(self):
        return self.filter(role="primary", is_deleted=False)

    def gallery_images(self):
        return self.filter(role="gallery", is_deleted=False)

    def active_images(self):
        return self.filter(is_deleted=False)

    def ordered(self):
        return self.order_by("product_id", "display_order", "id")