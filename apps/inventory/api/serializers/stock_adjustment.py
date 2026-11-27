from rest_framework import serializers

from apps.inventory.models import StockAdjustment, StockAdjustmentLine
from apps.inventory.validators import validate_movement_note, validate_positive_quantity

__all__ = ["StockAdjustmentLineSerializer", "StockAdjustmentSerializer", "StockAdjustmentCreateSerializer", "StockAdjustmentLineWriteSerializer"]


class StockAdjustmentLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockAdjustmentLine
        fields = ("id", "product", "quantity", "book_quantity", "applied_movement")
        read_only_fields = fields


class StockAdjustmentSerializer(serializers.ModelSerializer):
    lines = StockAdjustmentLineSerializer(many=True, read_only=True)

    class Meta:
        model = StockAdjustment
        fields = ("id", "warehouse", "reason", "status", "note", "lines", "posted_at", "created_at", "updated_at")
        read_only_fields = fields


class StockAdjustmentLineWriteSerializer(serializers.Serializer):
    product = serializers.UUIDField()
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4)
    book_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, required=False, default=0, validators=[validate_positive_quantity])


class StockAdjustmentCreateSerializer(serializers.Serializer):
    warehouse = serializers.UUIDField()
    reason = serializers.UUIDField()
    lines = StockAdjustmentLineWriteSerializer(many=True, allow_empty=False)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="", validators=[validate_movement_note])

    def validate_lines(self, value):
        if not value:
            raise serializers.ValidationError("At least one adjustment line is required.")
        seen = set()
        for line in value:
            if line["quantity"] == 0:
                raise serializers.ValidationError("Adjustment line quantity must be non-zero.")
            if line["product"] in seen:
                raise serializers.ValidationError("Duplicate product in adjustment lines.")
            seen.add(line["product"])
        return value