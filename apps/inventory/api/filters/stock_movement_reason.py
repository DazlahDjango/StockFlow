from django_filters import rest_framework as filters

from apps.inventory.constants import MovementType
from apps.inventory.models import StockMovementReason

__all__ = ["StockMovementReasonFilter"]


class StockMovementReasonFilter(filters.FilterSet):
    code = filters.CharFilter(field_name="code", lookup_expr="iexact")
    movement_type = filters.ChoiceFilter(choices=MovementType.choices)
    movement_types = filters.MultipleChoiceFilter(field_name="movement_type", choices=MovementType.choices)
    is_system = filters.BooleanFilter(field_name="is_system")
    is_active = filters.BooleanFilter(field_name="is_active")
    search = filters.CharFilter(method="filter_search")
    order = filters.OrderingFilter(fields=(("code", "code"), ("label", "label"), ("created_at", "created_at")))

    class Meta:
        model = StockMovementReason
        fields = ("code", "movement_type", "movement_types", "is_system", "is_active", "search")

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(code__icontains=value) | queryset.filter(label__icontains=value)