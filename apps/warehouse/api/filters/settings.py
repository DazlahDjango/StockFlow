import django_filters

from apps.warehouse.constants import LocationCapacityEnforcement, LocationCodeStrategy
from apps.warehouse.models import WarehouseSettings


class SettingsFilter(django_filters.FilterSet):
    warehouse = django_filters.UUIDFilter(field_name="warehouse_id")
    allow_negative_stock = django_filters.BooleanFilter()
    require_location_on_movement = django_filters.BooleanFilter()
    require_bin_on_movement = django_filters.BooleanFilter()
    require_assignment_for_operations = django_filters.BooleanFilter()
    location_capacity_enforcement = django_filters.MultipleChoiceFilter(choices=LocationCapacityEnforcement.choices)
    location_code_strategy = django_filters.MultipleChoiceFilter(choices=LocationCodeStrategy.choices)
    is_deleted = django_filters.BooleanFilter(method="filter_is_deleted")
    updated_after = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")
    ordering = django_filters.OrderingFilter(
        fields=(
            ("warehouse", "warehouse"),
            ("created_at", "created_at"),
            ("updated_at", "updated_at"),
        ),
    )

    class Meta:
        model = WarehouseSettings
        fields = (
            "warehouse", "allow_negative_stock", "require_location_on_movement",
            "require_bin_on_movement", "require_assignment_for_operations",
            "location_capacity_enforcement", "location_code_strategy",
            "is_deleted", "updated_after", "updated_before", "ordering",
        )

    def filter_is_deleted(self, queryset, name, value):
        if value is True:
            return queryset.filter(is_deleted=True)
        if value is False:
            return queryset.filter(is_deleted=False)
        return queryset