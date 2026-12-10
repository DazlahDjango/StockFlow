# apps/sales/api/serializers/dispatch.py

from rest_framework import serializers

from apps.sales.api.serializers.base import TenantScopedSerializerMixin
from apps.sales.constants import DispatchStatus
from apps.sales.models import Dispatch

__all__ = [
    "DispatchListSerializer",
    "DispatchDetailSerializer",
    "DispatchCreateSerializer",
    "DispatchFailSerializer",
    "DispatchCancelSerializer",
]


class DispatchListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Dispatch
        fields = (
            "id",
            "dispatch_number",
            "order_id",
            "fulfilment_id",
            "customer_id",
            "warehouse_id",
            "status",
            "carrier",
            "tracking_number",
            "quantity_dispatched",
            "dispatched_at",
            "expected_delivery_at",
            "delivered_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class DispatchDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Dispatch
        fields = (
            "id",
            "tenant_id",
            "dispatch_number",
            "order_id",
            "fulfilment_id",
            "customer_id",
            "warehouse_id",
            "status",
            "carrier",
            "tracking_number",
            "shipping_method",
            "quantity_dispatched",
            "dispatched_at",
            "expected_delivery_at",
            "delivered_at",
            "failed_at",
            "returned_at",
            "cancelled_at",
            "shipped_from",
            "shipped_to",
            "notes",
            "metadata",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class DispatchCreateSerializer(serializers.Serializer):
    fulfilment_id = serializers.IntegerField()
    carrier = serializers.CharField(required=False, allow_blank=True, max_length=128)
    tracking_number = serializers.CharField(required=False, allow_blank=True, max_length=128)
    expected_delivery_at = serializers.DateTimeField(required=False, allow_null=True)
    shipped_to = serializers.DictField(required=False)


class DispatchFailSerializer(serializers.Serializer):
    reason = serializers.CharField()


class DispatchCancelSerializer(serializers.Serializer):
    reason = serializers.CharField()