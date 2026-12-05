from rest_framework import serializers

from apps.catalog.models import Product
from apps.inventory.models import StockAdjustment, StockAdjustmentLine
from apps.inventory.models import StockMovementReason
from apps.warehouse.models import Warehouse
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
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.none())
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4)
    book_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, required=False, default=0, validators=[validate_positive_quantity])


class StockAdjustmentCreateSerializer(serializers.Serializer):
    warehouse = serializers.PrimaryKeyRelatedField(queryset=Warehouse.objects.none())
    reason = serializers.PrimaryKeyRelatedField(queryset=StockMovementReason.objects.none())
    lines = StockAdjustmentLineWriteSerializer(many=True, allow_empty=False)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="", validators=[validate_movement_note])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        tenant = self.context.get("tenant")
        if tenant is not None:
            self.fields["warehouse"].queryset = Warehouse.objects.for_tenant(tenant)
            self.fields["reason"].queryset = StockMovementReason.objects.for_tenant(tenant)
            self.fields["lines"].child.fields["product"].queryset = Product.objects.for_tenant(tenant)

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