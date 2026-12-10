# apps/sales/api/serializers/cancellation.py

from rest_framework import serializers

from apps.sales.api.serializers.base import TenantScopedSerializerMixin
from apps.sales.constants import CancellationReason, CancellationStatus
from apps.sales.models import Cancellation

__all__ = [
    "CancellationListSerializer",
    "CancellationDetailSerializer",
    "CancellationRequestSerializer",
    "CancellationRejectSerializer",
]


class CancellationListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Cancellation
        fields = (
            "id",
            "order_id",
            "reference",
            "status",
            "reason",
            "requested_by_id",
            "requested_at",
            "approved_by_id",
            "approved_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class CancellationDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Cancellation
        fields = (
            "id",
            "tenant_id",
            "order_id",
            "reference",
            "status",
            "reason",
            "reason_details",
            "requested_by_id",
            "requested_at",
            "approved_by_id",
            "approved_at",
            "rejected_by_id",
            "rejected_at",
            "rejection_reason",
            "completed_at",
            "release_reservations",
            "restock_dispatched",
            "notes",
            "metadata",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class CancellationRequestSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    reason = serializers.ChoiceField(choices=CancellationReason.choices)
    reason_details = serializers.CharField(required=False, allow_blank=True, max_length=500)

    def validate(self, attrs):
        if attrs["reason"] == CancellationReason.OTHER and not attrs.get("reason_details"):
            raise serializers.ValidationError({"reason_details": "Detailed reason is required for 'other'."})
        return attrs


class CancellationRejectSerializer(serializers.Serializer):
    reason = serializers.CharField()