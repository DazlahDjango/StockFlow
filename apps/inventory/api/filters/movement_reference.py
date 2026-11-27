from django_filters import rest_framework as filters

from apps.inventory.constants import ReferenceType
from apps.inventory.models import MovementReference

__all__ = ["MovementReferenceFilter"]


class MovementReferenceFilter(filters.FilterSet):
    idempotency_key = filters.CharFilter(field_name="idempotency_key", lookup_expr="exact")
    reference_type = filters.ChoiceFilter(choices=ReferenceType.choices)
    reference_id = filters.CharFilter(field_name="reference_id", lookup_expr="exact")
    claimed = filters.BooleanFilter(method="filter_claimed")
    claimed_after = filters.IsoDateTimeFilter(field_name="claimed_at", lookup_expr="gte")
    claimed_before = filters.IsoDateTimeFilter(field_name="claimed_at", lookup_expr="lte")
    order = filters.OrderingFilter(fields=(("claimed_at", "claimed_at"), ("created_at", "created_at")))

    class Meta:
        model = MovementReference
        fields = ("idempotency_key", "reference_type", "reference_id", "claimed", "claimed_after", "claimed_before")

    def filter_claimed(self, queryset, name, value):
        if value is None:
            return queryset
        if value:
            return queryset.claimed()
        return queryset.unclaimed()