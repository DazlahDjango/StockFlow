# apps/reporting/api/filters/base.py
import django_filters
from django.db.models import Q

from apps.reporting.utils import parse_iso_date

__all__ = ["BaseReportFilter", "DateRangeFilter", "WarehouseFilter", "ProductFilter", "CategoryFilter", "SupplierFilter", "StatusFilter", "SearchFilter", "BooleanFilter"]


class DateRangeFilter(django_filters.FilterSet):
    start_date = django_filters.DateFilter(method="filter_start_date")
    end_date = django_filters.DateFilter(method="filter_end_date")

    date_field = "created_at"

    def filter_start_date(self, queryset, name, value):
        parsed = parse_iso_date(value)
        if parsed is None:
            return queryset
        return queryset.filter(**{f"{self.date_field}__gte": parsed})

    def filter_end_date(self, queryset, name, value):
        parsed = parse_iso_date(value)
        if parsed is None:
            return queryset
        return queryset.filter(**{f"{self.date_field}__lte": parsed})


class WarehouseFilter(django_filters.FilterSet):
    warehouse_id = django_filters.NumberFilter(method="filter_warehouse_id")
    warehouse_ids = django_filters.BaseInFilter(field_name="warehouse_id", lookup_expr="in")

    def filter_warehouse_id(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(warehouse_id=value)


class ProductFilter(django_filters.FilterSet):
    product_id = django_filters.NumberFilter(method="filter_product_id")
    product_ids = django_filters.BaseInFilter(field_name="product_id", lookup_expr="in")

    def filter_product_id(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(product_id=value)


class CategoryFilter(django_filters.FilterSet):
    category_id = django_filters.NumberFilter(method="filter_category_id")
    category_ids = django_filters.BaseInFilter(field_name="category_id", lookup_expr="in")

    def filter_category_id(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(category_id=value)


class SupplierFilter(django_filters.FilterSet):
    supplier_id = django_filters.NumberFilter(method="filter_supplier_id")
    supplier_ids = django_filters.BaseInFilter(field_name="supplier_id", lookup_expr="in")

    def filter_supplier_id(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(supplier_id=value)


class StatusFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(method="filter_status")
    statuses = django_filters.BaseInFilter(field_name="status", lookup_expr="in")

    def filter_status(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(status=value)


class SearchFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    search_fields = ()

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term or not self.search_fields:
            return queryset
        condition = Q()
        for field in self.search_fields:
            condition |= Q(**{f"{field}__icontains": term})
        return queryset.filter(condition)


class BooleanFilter(django_filters.FilterSet):
    pass


class BaseReportFilter(django_filters.FilterSet):
    search_fields = ()

    class Meta:
        abstract = True