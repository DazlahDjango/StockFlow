from rest_framework import serializers

from apps.inventory.models import MovementReference

__all__ = ["MovementReferenceSerializer"]


class MovementReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = MovementReference
        fields = ("id", "idempotency_key", "reference_type", "reference_id", "claimed_at", "result_summary", "created_at")
        read_only_fields = fields