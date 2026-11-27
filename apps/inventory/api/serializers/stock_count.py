from rest_framework import serializers

from apps.inventory.models import StockCount, StockCountLine
from apps.inventory.validators import validate_movement_note, validate_non_negative_quantity

__all__ = ["StockCountLineSerializer", "StockCountSerializer", "StockCountCreateSerializer", "StockCountSubmitSerializer", "StockCountEntrySerializer", "VarianceReportSerializer"]


class StockCountLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockCountLine
        fields = ("id", "product", "book_quantity", "counted_quantity", "variance", "applied_movement")
        read_only_fields = fields


class StockCountSerializer(serializers.ModelSerializer):
    lines = StockCountLineSerializer(many=True, read_only=True)

    class Meta:
        model = StockCount
        fields = ("id", "warehouse", "status", "note", "lines", "opened_at", "posted_at", "created_at", "updated_at")
        read_only_fields = fields


class StockCountCreateSerializer(serializers.Serializer):
    warehouse = serializers.UUIDField()
    products = serializers.ListField(child=serializers.UUIDField(), required=False, allow_empty=True)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="", validators=[validate_movement_note])


class StockCountEntrySerializer(serializers.Serializer):
    product = serializers.UUIDField()
    counted_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, validators=[validate_non_negative_quantity])
    book_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, required=False, default=0, validators=[validate_non_negative_quantity])


class StockCountSubmitSerializer(serializers.Serializer):
    entries = StockCountEntrySerializer(many=True, allow_empty=False)


class VarianceReportSerializer(serializers.Serializer):
    product_id = serializers.CharField()
    book_quantity = serializers.CharField()
    counted_quantity = serializers.CharField()
    variance = serializers.CharField()