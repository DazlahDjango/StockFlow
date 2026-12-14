# apps/reporting/api/filters/warehouse.py
import django_filters

__all__ = ["WarehouseBalanceFilter", "WarehouseTransferFilter", "WarehouseSettingsFilter", "WarehouseListFilter"]


class WarehouseListFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    warehouse_type = django_filters.CharFilter(field_name="warehouse_type")
    visibility = django_filters.CharFilter(field_name="visibility")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        from django.db.models import Q
        return queryset.filter(Q(name__icontains=term) | Q(code__icontains=term) | Q(slug__icontains=term))


class WarehouseBalanceFilter(django_filters.FilterSet):
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")
    product_id = django_filters.NumberFilter(field_name="product_id")
    has_stock = django_filters.BooleanFilter(method="filter_has_stock")

    def filter_has_stock(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.filter(quantity_on_hand__gt=0)
        return queryset.filter(quantity_on_hand=0)


class WarehouseTransferFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    source_warehouse_id = django_filters.NumberFilter(field_name="source_warehouse_id")
    destination_warehouse_id = django_filters.NumberFilter(field_name="destination_warehouse_id")


class WarehouseSettingsFilter(django_filters.FilterSet):
    allow_negative_stock = django_filters.BooleanFilter(field_name="allow_negative_stock")
    require_location_on_movement = django_filters.BooleanFilter(field_name="require_location_on_movement")
    require_bin_on_movement = django_filters.BooleanFilter(field_name="require_bin_on_movement")
    require_assignment_for_operations = django_filters.BooleanFilter(field_name="require_assignment_for_operations")