from django_filters import rest_framework as filters


class BaseFilterSet(filters.FilterSet):
    ordering = filters.OrderingFilter(fields=())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.filters.pop("ordering", None)


class SearchFilterMixin:
    search = filters.CharFilter(method="filter_search", label="Search")


class DateRangeFilterMixin:
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")


class ActiveFilterMixin:
    is_active = filters.BooleanFilter(field_name="is_active")


class SoftDeleteFilterMixin:
    include_deleted = filters.BooleanFilter(method="filter_include_deleted", label="Include deleted")

    def filter_include_deleted(self, queryset, name, value):
        if value:
            return queryset.model.all_objects.filter(pk__in=queryset.values_list("pk", flat=True))
        return queryset