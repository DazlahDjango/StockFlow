# apps/catalog/querysets/product.py

from django.db.models import Count, Q
from django.db import models
from apps.catalog.querysets.base import CatalogTenantQuerySet


class ProductQuerySet(CatalogTenantQuerySet):
    def by_sku(self, sku):
        if not sku:
            return self.none()
        return self.filter(sku=sku)

    def by_slug(self, slug):
        if not slug:
            return self.none()
        return self.filter(slug=slug)

    def by_barcode(self, barcode):
        if not barcode:
            return self.none()
        return self.filter(barcode=barcode)

    def in_category(self, category):
        if category is None:
            return self.none()
        category_id = category.pk if hasattr(category, "pk") else category
        return self.filter(category_id=category_id)

    def in_categories(self, category_ids):
        if not category_ids:
            return self.none()
        return self.filter(category_id__in=list(category_ids))

    def stock_tracked(self):
        return self.filter(is_stock_tracked=True)

    def purchasable(self):
        return self.filter(is_purchasable=True)

    def sellable(self):
        return self.filter(is_sellable=True)

    def active_products(self):
        return self.filter(is_deleted=False, status="active")

    def by_lifecycle_stage(self, stage):
        if not stage:
            return self
        return self.filter(lifecycle_stage=stage)

    def by_product_type(self, product_type):
        if not product_type:
            return self
        return self.filter(product_type=product_type)

    def with_variant_counts(self):
        return self.annotate(variant_count=Count("variants", filter=Q(variants__is_deleted=False)))

    def with_image_counts(self):
        return self.annotate(image_count=Count("images", filter=Q(images__is_deleted=False)))

    def with_attribute_counts(self):
        return self.annotate(attribute_count=Count("attribute_values", filter=Q(attribute_values__is_deleted=False)))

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
            | Q(slug__icontains=term)
            | Q(short_description__icontains=term)
            | Q(description__icontains=term)
        )

    def low_stock(self):
        return self.filter(is_stock_tracked=True, low_stock_threshold__gt=0).filter(quantity_on_hand__lte=models.F("low_stock_threshold"))

    def ordered(self):
        return self.order_by("name", "id")