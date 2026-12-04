from django.db.models import Q
from django_filters import rest_framework as filters
from apps.common.models.audit import AuditEvent
from apps.common.constants import AuditAction


class AuditEventFilter(filters.FilterSet):
    action = filters.MultipleChoiceFilter(choices=AuditAction.choices)
    target_type = filters.CharFilter(lookup_expr="iexact")
    target_id = filters.CharFilter(lookup_expr="iexact")
    actor = filters.UUIDFilter(field_name="actor_id")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    search = filters.CharFilter(method="filter_search")

    class Meta:
        model = AuditEvent
        fields = ()

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(
            Q(target_id__icontains=value) | 
            Q(target_type__icontains=value) |
            Q(actor__email__icontains=value)
        )