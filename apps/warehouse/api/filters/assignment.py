import django_filters
from django.db.models import Q

from apps.warehouse.constants import AssignmentRole, AssignmentStatus
from apps.warehouse.models import UserWarehouseAssignment


class AssignmentFilter(django_filters.FilterSet):
    warehouse = django_filters.UUIDFilter(field_name="warehouse_id")
    user = django_filters.UUIDFilter(field_name="user_id")
    role = django_filters.MultipleChoiceFilter(choices=AssignmentRole.choices)
    status = django_filters.MultipleChoiceFilter(choices=AssignmentStatus.choices)
    is_primary = django_filters.BooleanFilter()
    is_deleted = django_filters.BooleanFilter(method="filter_is_deleted")
    search = django_filters.CharFilter(method="filter_search")
    assigned_after = django_filters.IsoDateTimeFilter(field_name="assigned_at", lookup_expr="gte")
    assigned_before = django_filters.IsoDateTimeFilter(field_name="assigned_at", lookup_expr="lte")
    revoked_after = django_filters.IsoDateTimeFilter(field_name="revoked_at", lookup_expr="gte")
    revoked_before = django_filters.IsoDateTimeFilter(field_name="revoked_at", lookup_expr="lte")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    ordering = django_filters.OrderingFilter(
        fields=(
            ("user", "user"),
            ("warehouse", "warehouse"),
            ("role", "role"),
            ("status", "status"),
            ("assigned_at", "assigned_at"),
            ("created_at", "created_at"),
        ),
    )

    class Meta:
        model = UserWarehouseAssignment
        fields = (
            "warehouse", "user", "role", "status", "is_primary", "is_deleted",
            "search", "assigned_after", "assigned_before",
            "revoked_after", "revoked_before",
            "created_after", "created_before", "ordering",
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
        return queryset.filter(Q(user__email__icontains=term) | Q(user__first_name__icontains=term) | Q(user__last_name__icontains=term) | Q(notes__icontains=term))