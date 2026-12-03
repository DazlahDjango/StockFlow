import django_filters

from apps.warehouse.constants import CapacityUnit
from apps.warehouse.models import WarehouseCapacity


class CapacityFilter(django_filters.FilterSet):
    warehouse = django_filters.UUIDFilter(field_name="warehouse_id")
    location = django_filters.UUIDFilter(field_name="location_id")
    location_is_null = django_filters.BooleanFilter(field_name="location", lookup_expr="isnull")
    unit = django_filters.MultipleChoiceFilter(choices=CapacityUnit.choices)
    custom_unit = django_filters.CharFilter(lookup_expr="iexact")
    is_enabled = django_filters.BooleanFilter()
    is_deleted = django_filters.BooleanFilter(method="filter_is_deleted")
    capacity_min = django_filters.NumberFilter(field_name="capacity", lookup_expr="gte")
    capacity_max = django_filters.NumberFilter(field_name="capacity", lookup_expr="lte")
    used_min = django_filters.NumberFilter(field_name="used", lookup_expr="gte")
    used_max = django_filters.NumberFilter(field_name="used", lookup_expr="lte")
    has_usage = django_filters.BooleanFilter(method="filter_has_usage")
    ordering = django_filters.OrderingFilter(
        fields=(
            ("warehouse", "warehouse"),
            ("location", "location"),
            ("unit", "unit"),
            ("capacity", "capacity"),
            ("used", "used"),
            ("created_at", "created_at"),
            ("updated_at", "updated_at"),
        ),
    )

    class Meta:
        model = WarehouseCapacity
        fields = (
            "warehouse", "location", "location_is_null", "unit", "custom_unit",
            "is_enabled", "is_deleted",
            "capacity_min", "capacity_max", "used_min", "used_max",
            "has_usage", "ordering",
        )

    def filter_is_deleted(self, queryset, name, value):
        if value is True:
            return queryset.filter(is_deleted=True)
        if value is False:
            return queryset.filter(is_deleted=False)
        return queryset

    def filter_has_usage(self, queryset, name, value):
        if value is True:
            return queryset.filter(used__gt=0)
        if value is False:
            return queryset.filter(used=0)
        return queryset