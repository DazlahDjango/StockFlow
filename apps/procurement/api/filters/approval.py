from django_filters import rest_framework as filters

from apps.procurement.constants import ApprovalStatus, ApprovalTargetType
from apps.procurement.models import Approval


class ApprovalFilter(filters.FilterSet):
    status = filters.MultipleChoiceFilter(choices=ApprovalStatus.choices)
    target_type = filters.ChoiceFilter(choices=ApprovalTargetType.choices)
    target_id = filters.CharFilter()
    assigned_to = filters.UUIDFilter(field_name="assigned_to_id")
    decided_by = filters.UUIDFilter(field_name="decided_by_id")
    required_role = filters.CharFilter(lookup_expr="iexact")
    overdue = filters.BooleanFilter(method="filter_overdue")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Approval
        fields = ("status", "target_type", "target_id", "assigned_to", "decided_by", "required_role")

    def filter_overdue(self, queryset, name, value):
        from django.utils import timezone
        if value is True:
            return queryset.overdue(timezone.now())
        return queryset