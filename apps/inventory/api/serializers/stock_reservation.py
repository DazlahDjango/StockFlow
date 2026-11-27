from rest_framework import serializers

from apps.inventory.models import StockReservation
from apps.inventory.validators import validate_movement_reference, validate_positive_quantity

__all__ = ["StockReservationSerializer", "StockReservationCreateSerializer"]


class StockReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockReservation
        fields = ("id", "product", "warehouse", "quantity", "reference_type", "reference_id", "status", "expires_at", "committed_movement", "created_at", "updated_at")
        read_only_fields = fields


class StockReservationCreateSerializer(serializers.Serializer):
    product = serializers.UUIDField()
    warehouse = serializers.UUIDField()
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4, validators=[validate_positive_quantity])
    reference_type = serializers.CharField(max_length=32)
    reference_id = serializers.CharField(max_length=64, validators=[validate_movement_reference])
    expires_at = serializers.DateTimeField(required=False, allow_null=True)