from rest_framework import serializers

from apps.catalog.models import Product
from apps.inventory.models import StockMovement
from apps.inventory.models import StockMovementReason
from apps.warehouse.models import Warehouse
from apps.inventory.validators import validate_idempotency_key, validate_movement_note, validate_movement_reference, validate_positive_quantity

__all__ = ["StockMovementSerializer", "StockMovementPostSerializer"]


class StockMovementSerializer(serializers.ModelSerializer):
    reason_code = serializers.CharField(source="reason.code", read_only=True, allow_null=True)

    class Meta:
        model = StockMovement
        fields = ("id", "product", "warehouse", "movement_type", "direction", "quantity", "reference_type", "reference_id", "reason", "reason_code", "note", "occurred_at", "idempotency_key", "created_at", "created_by")
        read_only_fields = fields


class StockMovementPostSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    warehouse = serializers.PrimaryKeyRelatedField(queryset=Warehouse.objects.all())
    movement_type = serializers.CharField(max_length=32)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4, validators=[validate_positive_quantity])
    reference_type = serializers.CharField(max_length=32)
    reference_id = serializers.CharField(max_length=64, validators=[validate_movement_reference])
    reason = serializers.PrimaryKeyRelatedField(queryset=StockMovementReason.objects.all(), required=False, allow_null=True)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="", validators=[validate_movement_note])
    occurred_at = serializers.DateTimeField(required=False, allow_null=True)
    idempotency_key = serializers.CharField(max_length=128, validators=[validate_idempotency_key])