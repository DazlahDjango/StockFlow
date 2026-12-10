# apps/sales/api/serializers/return_order.py

from rest_framework import serializers

from apps.sales.api.serializers.base import ActorContextMixin, TenantScopedSerializerMixin
from apps.sales.api.serializers.return_order_line import (
    ReturnOrderLineCreateSerializer,
    ReturnOrderLineListSerializer,
)
from apps.sales.constants import ReturnReason, ReturnStatus
from apps.sales.models import ReturnOrder

__all__ = [
    "ReturnOrderListSerializer",
    "ReturnOrderDetailSerializer",
    "ReturnOrderCreateSerializer",
    "ReturnOrderDecisionSerializer",
]


class ReturnOrderListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = ReturnOrder
        fields = (
            "id",
            "return_number",
            "order_id",
            "dispatch_id",
            "customer_id",
            "warehouse_id",
            "status",
            "reason",
            "quantity_returned",
            "refund_amount",
            "requested_at",
            "approved_at",
            "received_at",
            "completed_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ReturnOrderDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    lines = ReturnOrderLineListSerializer(many=True, read_only=True)

    class Meta:
        model = ReturnOrder
        fields = (
            "id",
            "tenant_id",
            "return_number",
            "order_id",
            "dispatch_id",
            "customer_id",
            "warehouse_id",
            "status",
            "reason",
            "reason_details",
            "requested_at",
            "requested_by_id",
            "approved_at",
            "approved_by_id",
            "rejected_at",
            "rejected_by_id",
            "rejection_reason",
            "received_at",
            "completed_at",
            "quantity_returned",
            "quantity_restocked",
            "quantity_written_off",
            "refund_amount",
            "restock_fee",
            "currency",
            "notes",
            "internal_notes",
            "metadata",
            "lines",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ReturnOrderCreateSerializer(ActorContextMixin, serializers.Serializer):
    order_id = serializers.IntegerField()
    dispatch_id = serializers.IntegerField(required=False, allow_null=True)
    warehouse_id = serializers.IntegerField(required=False, allow_null=True)
    reason = serializers.ChoiceField(choices=ReturnReason.choices)
    reason_details = serializers.CharField(required=False, allow_blank=True, max_length=500)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)
    lines = ReturnOrderLineCreateSerializer(many=True)

    def validate_lines(self, value):
        if not value:
            raise serializers.ValidationError("At least one return line is required.")
        return value


class ReturnOrderDecisionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=("approve", "reject", "receive", "complete"))
    reason = serializers.CharField(required=False, allow_blank=True, max_length=500)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)

    def validate(self, attrs):
        if attrs["action"] == "reject" and not attrs.get("reason"):
            raise serializers.ValidationError({"reason": "A rejection reason is required."})
        return attrs