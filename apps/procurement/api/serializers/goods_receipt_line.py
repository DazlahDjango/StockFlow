from rest_framework import serializers

from apps.procurement.models import GoodsReceiptLine
from apps.procurement.validators import (
    validate_line_note,
    validate_product_sku,
    validate_receipt_line_quantity,
    validate_unit_of_measure,
)


class GoodsReceiptLineSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    goods_receipt = serializers.PrimaryKeyRelatedField(read_only=True)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4, validators=[validate_receipt_line_quantity])
    product_sku = serializers.CharField(max_length=64, required=False, allow_blank=True, validators=[validate_product_sku])
    unit_of_measure = serializers.CharField(max_length=32, required=False, allow_blank=True, validators=[validate_unit_of_measure])
    notes = serializers.CharField(required=False, allow_blank=True, validators=[validate_line_note])

    class Meta:
        model = GoodsReceiptLine
        fields = (
            "id",
            "goods_receipt",
            "purchase_order_line",
            "product",
            "product_sku",
            "product_name",
            "unit_of_measure",
            "quantity",
            "status",
            "position",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "status", "created_at", "updated_at")