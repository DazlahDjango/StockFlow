# apps/sales/api/serializers/fulfilment.py

from rest_framework import serializers

from apps.sales.api.serializers.base import TenantScopedSerializerMixin
from apps.sales.constants import FulfilmentStatus
from apps.sales.models import Fulfilment

__all__ = [
    "FulfilmentListSerializer",
    "FulfilmentDetailSerializer",
    "FulfilmentPickSerializer",
    "FulfilmentPackSerializer",
]


class FulfilmentListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Fulfilment
        fields = (
            "id",
            "fulfilment_number",
            "order_id",
            "warehouse_id",
            "dispatch_id",
            "status",
            "quantity_required",
            "quantity_fulfilled",
            "started_at",
            "picked_at",
            "packed_at",
            "dispatched_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class FulfilmentDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Fulfilment
        fields = (
            "id",
            "tenant_id",
            "fulfilment_number",
            "order_id",
            "warehouse_id",
            "dispatch_id",
            "status",
            "quantity_required",
            "quantity_fulfilled",
            "started_at",
            "picked_at",
            "packed_at",
            "dispatched_at",
            "completed_at",
            "assigned_to_id",
            "notes",
            "metadata",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class FulfilmentPickSerializer(serializers.Serializer):
    quantity = serializers.DecimalField(max_digits=18, decimal_places=3)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)


class FulfilmentPackSerializer(serializers.Serializer):
    quantity = serializers.DecimalField(max_digits=18, decimal_places=3)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)