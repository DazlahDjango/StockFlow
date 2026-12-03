# apps/catalog/api/filters/product_image.py

import django_filters

from apps.catalog.constants import ProductImageRole
from apps.catalog.models import ProductImage

__all__ = ["ProductImageFilter"]


class ProductImageFilter(django_filters.FilterSet):
    product = django_filters.UUIDFilter(field_name="product_id")
    product_sku = django_filters.CharFilter(field_name="product__sku", lookup_expr="iexact")
    variant = django_filters.UUIDFilter(field_name="variant_id")
    role = django_filters.ChoiceFilter(choices=ProductImageRole.choices)
    role_in = django_filters.BaseInFilter(field_name="role", lookup_expr="in")
    is_primary = django_filters.BooleanFilter(field_name="is_primary")
    has_checksum = django_filters.BooleanFilter(method="filter_has_checksum")
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = ProductImage
        fields = (
            "product",
            "product_sku",
            "variant",
            "role",
            "role_in",
            "is_primary",
            "has_checksum",
            "is_deleted",
            "created_after",
            "created_before",
        )

    def filter_has_checksum(self, queryset, name, value):
        if value in (None, ""):
            return queryset
        if value:
            return queryset.exclude(checksum="")
        return queryset.filter(checksum="")