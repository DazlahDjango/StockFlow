import django_filters
from django.db.models import Q

from apps.warehouse.constants import LocationStatus, LocationType
from apps.warehouse.models import Location


class LocationFilter(django_filters.FilterSet):
    warehouse = django_filters.UUIDFilter(field_name="warehouse_id")
    parent = django_filters.UUIDFilter(field_name="parent_id")
    parent_is_null = django_filters.BooleanFilter(field_name="parent", lookup_expr="isnull")
    location_type = django_filters.MultipleChoiceFilter(choices=LocationType.choices)
    status = django_filters.MultipleChoiceFilter(choices=LocationStatus.choices)
    code = django_filters.CharFilter(lookup_expr="iexact")
    slug = django_filters.CharFilter(lookup_expr="iexact")
    barcode = django_filters.CharFilter(lookup_expr="iexact")
    is_pickable = django_filters.BooleanFilter()
    is_receivable = django_filters.BooleanFilter()
    is_deleted = django_filters.BooleanFilter(method="filter_is_deleted")
    is_default_receiving = django_filters.BooleanFilter()
    is_default_dispatch = django_filters.BooleanFilter()
    is_default_returns = django_filters.BooleanFilter()
    is_default_quarantine = django_filters.BooleanFilter()
    depth_min = django_filters.NumberFilter(field_name="depth", lookup_expr="gte")
    depth_max = django_filters.NumberFilter(field_name="depth", lookup_expr="lte")
    search = django_filters.CharFilter(method="filter_search")
    subtree_of = django_filters.UUIDFilter(method="filter_subtree_of")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = django_filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")
    ordering = django_filters.OrderingFilter(
        fields=(
            ("code", "code"),
            ("name", "name"),
            ("path", "path"),
            ("depth", "depth"),
            ("sort_order", "sort_order"),
            ("created_at", "created_at"),
            ("updated_at", "updated_at"),
        ),
    )

    class Meta:
        model = Location
        fields = (
            "warehouse", "parent", "parent_is_null", "location_type", "status",
            "code", "slug", "barcode", "is_pickable", "is_receivable", "is_deleted",
            "is_default_receiving", "is_default_dispatch", "is_default_returns", "is_default_quarantine",
            "depth_min", "depth_max", "search", "subtree_of",
            "created_after", "created_before", "updated_after", "updated_before",
            "ordering",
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
        return queryset.filter(Q(code__icontains=term) | Q(name__icontains=term) | Q(slug__icontains=term) | Q(barcode__icontains=term))

    def filter_subtree_of(self, queryset, name, value):
        if not value:
            return queryset
        root = queryset.model.objects.filter(pk=value).only("path").first()
        if root is None or not root.path:
            return queryset.none()
        return queryset.filter(Q(pk=root.pk) | Q(path__startswith=f"{root.path}/"))