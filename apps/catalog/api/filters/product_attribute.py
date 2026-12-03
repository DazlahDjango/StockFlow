# apps/catalog/api/filters/product_attribute.py

import django_filters
from django.db.models import Q

from apps.catalog.constants import AttributeScope, AttributeValueType, CatalogStatus
from apps.catalog.models import ProductAttribute, ProductAttributeValue

__all__ = ["ProductAttributeFilter", "ProductAttributeValueFilter"]


class ProductAttributeFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search", label="Search")
    code = django_filters.CharFilter(field_name="code", lookup_expr="iexact")
    code_in = django_filters.BaseInFilter(field_name="code", lookup_expr="in")
    scope = django_filters.ChoiceFilter(choices=AttributeScope.choices)
    scope_in = django_filters.BaseInFilter(field_name="scope", lookup_expr="in")
    value_type = django_filters.ChoiceFilter(choices=AttributeValueType.choices)
    value_type_in = django_filters.BaseInFilter(field_name="value_type", lookup_expr="in")
    status = django_filters.ChoiceFilter(choices=CatalogStatus.choices)
    status_in = django_filters.BaseInFilter(field_name="status", lookup_expr="in")
    is_required = django_filters.BooleanFilter(field_name="is_required")
    is_filterable = django_filters.BooleanFilter(field_name="is_filterable")
    is_variant_defining = django_filters.BooleanFilter(field_name="is_variant_defining")
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")

    class Meta:
        model = ProductAttribute
        fields = (
            "search",
            "code",
            "code_in",
            "scope",
            "scope_in",
            "value_type",
            "value_type_in",
            "status",
            "status_in",
            "is_required",
            "is_filterable",
            "is_variant_defining",
            "is_deleted",
            "created_after",
            "created_before",
            "updated_after",
            "updated_before",
        )

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        term = value.strip()
        if not term:
            return queryset
        return queryset.filter(Q(name__icontains=term) | Q(code__icontains=term) | Q(description__icontains=term))


class ProductAttributeValueFilter(django_filters.FilterSet):
    attribute = django_filters.UUIDFilter(field_name="attribute_id")
    attribute_code = django_filters.CharFilter(field_name="attribute__code", lookup_expr="iexact")
    product = django_filters.UUIDFilter(field_name="product_id")
    product_sku = django_filters.CharFilter(field_name="product__sku", lookup_expr="iexact")
    variant = django_filters.UUIDFilter(field_name="variant_id")
    variant_sku = django_filters.CharFilter(field_name="variant__sku", lookup_expr="iexact")
    value_text = django_filters.CharFilter(field_name="value_text", lookup_expr="icontains")
    value_number_min = django_filters.NumberFilter(field_name="value_number", lookup_expr="gte")
    value_number_max = django_filters.NumberFilter(field_name="value_number", lookup_expr="lte")
    value_boolean = django_filters.BooleanFilter(field_name="value_boolean")
    value_date_from = django_filters.DateFilter(field_name="value_date", lookup_expr="gte")
    value_date_to = django_filters.DateFilter(field_name="value_date", lookup_expr="lte")
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")

    class Meta:
        model = ProductAttributeValue
        fields = (
            "attribute",
            "attribute_code",
            "product",
            "product_sku",
            "variant",
            "variant_sku",
            "value_text",
            "value_number_min",
            "value_number_max",
            "value_boolean",
            "value_date_from",
            "value_date_to",
            "is_deleted",
        )