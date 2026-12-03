import django_filters
from django.db.models import Q

from apps.warehouse.constants import WarehouseStatus, WarehouseType, WarehouseVisibility
from apps.warehouse.models import Warehouse


class WarehouseFilter(django_filters.FilterSet):
    status = django_filters.MultipleChoiceFilter(choices=WarehouseStatus.choices)
    warehouse_type = django_filters.MultipleChoiceFilter(choices=WarehouseType.choices)
    visibility = django_filters.MultipleChoiceFilter(choices=WarehouseVisibility.choices)
    is_default = django_filters.BooleanFilter()
    is_deleted = django_filters.BooleanFilter(method="filter_is_deleted")
    code = django_filters.CharFilter(lookup_expr="iexact")
    slug = django_filters.CharFilter(lookup_expr="iexact")
    search = django_filters.CharFilter(method="filter_search")
    country = django_filters.CharFilter(lookup_expr="iexact")
    city = django_filters.CharFilter(lookup_expr="icontains")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")
    ordering = django_filters.OrderingFilter(
        fields=(
            ("name", "name"),
            ("code", "code"),
            ("status", "status"),
            ("warehouse_type", "warehouse_type"),
            ("created_at", "created_at"),
            ("updated_at", "updated_at"),
        ),
        field_name="ordering",
    )

    class Meta:
        model = Warehouse
        fields = (
            "status", "warehouse_type", "visibility", "is_default", "is_deleted",
            "code", "slug", "country", "city",
            "created_after", "created_before", "updated_after", "updated_before",
            "search", "ordering",
        )

    def filter_is_deleted(self, queryset, name, value):
        if value is True:
            return queryset.filter(is_deleted=True)
        if value is False:
            return queryset.filter(is_deleted=False)
        return queryset

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        term = value.strip()
        if not term:
            return queryset
        return queryset.filter(Q(code__icontains=term) | Q(name__icontains=term) | Q(slug__icontains=term) | Q(description__icontains=term))