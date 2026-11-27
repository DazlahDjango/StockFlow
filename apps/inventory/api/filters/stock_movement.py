from django_filters import rest_framework as filters

from apps.inventory.constants import MovementDirection, MovementType, ReferenceType
from apps.inventory.models import StockMovement

__all__ = ["StockMovementFilter"]


class StockMovementFilter(filters.FilterSet):
    product = filters.UUIDFilter(field_name="product_id")
    warehouse = filters.UUIDFilter(field_name="warehouse_id")
    movement_type = filters.ChoiceFilter(choices=MovementType.choices)
    movement_types = filters.MultipleChoiceFilter(field_name="movement_type", choices=MovementType.choices)
    direction = filters.ChoiceFilter(choices=MovementDirection.choices)
    reference_type = filters.ChoiceFilter(choices=ReferenceType.choices)
    reference_id = filters.CharFilter(field_name="reference_id", lookup_expr="exact")
    reason = filters.UUIDFilter(field_name="reason_id")
    idempotency_key = filters.CharFilter(field_name="idempotency_key", lookup_expr="exact")
    occurred_after = filters.IsoDateTimeFilter(field_name="occurred_at", lookup_expr="gte")
    occurred_before = filters.IsoDateTimeFilter(field_name="occurred_at", lookup_expr="lte")
    min_quantity = filters.NumberFilter(field_name="quantity", lookup_expr="gte")
    max_quantity = filters.NumberFilter(field_name="quantity", lookup_expr="lte")
    inbound = filters.BooleanFilter(method="filter_inbound")
    outbound = filters.BooleanFilter(method="filter_outbound")
    order = filters.OrderingFilter(fields=(("occurred_at", "occurred_at"), ("created_at", "created_at"), ("quantity", "quantity")))

    class Meta:
        model = StockMovement
        fields = ("product", "warehouse", "movement_type", "movement_types", "direction", "reference_type", "reference_id", "reason", "idempotency_key", "occurred_after", "occurred_before", "min_quantity", "max_quantity", "inbound", "outbound")

    def filter_inbound(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.inbound()

    def filter_outbound(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.outbound()