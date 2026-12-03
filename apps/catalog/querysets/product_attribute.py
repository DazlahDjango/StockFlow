# apps/catalog/querysets/product_attribute.py

from django.db.models import Q

from apps.catalog.querysets.base import CatalogTenantQuerySet


class ProductAttributeQuerySet(CatalogTenantQuerySet):
    def by_code(self, code):
        if not code:
            return self.none()
        return self.filter(code=code)

    def by_scope(self, scope):
        if not scope:
            return self
        return self.filter(scope=scope)

    def by_value_type(self, value_type):
        if not value_type:
            return self
        return self.filter(value_type=value_type)

    def required_attributes(self):
        return self.filter(is_required=True)

    def filterable_attributes(self):
        return self.filter(is_filterable=True)

    def variant_attributes(self):
        return self.filter(scope__in=("variant", "both"))

    def product_attributes(self):
        return self.filter(scope__in=("product", "both"))

    def active_attributes(self):
        return self.filter(is_deleted=False, status="active")

    def search(self, term):
        if not term:
            return self
        term = term.strip()
        if not term:
            return self
        return self.filter(Q(name__icontains=term) | Q(code__icontains=term) | Q(description__icontains=term))

    def ordered(self):
        return self.order_by("scope", "display_order", "name", "id")


class ProductAttributeValueQuerySet(CatalogTenantQuerySet):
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

    def for_attribute(self, attribute):
        if attribute is None:
            return self.none()
        attribute_id = attribute.pk if hasattr(attribute, "pk") else attribute
        return self.filter(attribute_id=attribute_id)

    def by_attribute_code(self, code):
        if not code:
            return self.none()
        return self.filter(attribute__code=code)

    def active_values(self):
        return self.filter(is_deleted=False)

    def ordered(self):
        return self.order_by("attribute__display_order", "id")