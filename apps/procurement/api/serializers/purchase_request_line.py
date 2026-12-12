from rest_framework import serializers

from apps.procurement.models import PurchaseRequestLine
from apps.procurement.validators import (
    validate_line_note,
    validate_order_line_quantity,
    validate_order_line_unit_price,
    validate_product_sku,
    validate_unit_of_measure,
)


class PurchaseRequestLineSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    purchase_request = serializers.PrimaryKeyRelatedField(read_only=True)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4, validators=[validate_order_line_quantity])
    estimated_unit_price = serializers.DecimalField(max_digits=18, decimal_places=4, required=False, validators=[validate_order_line_unit_price])
    line_total = serializers.DecimalField(max_digits=20, decimal_places=4, read_only=True)
    product_sku = serializers.CharField(max_length=64, required=False, allow_blank=True, validators=[validate_product_sku])
    unit_of_measure = serializers.CharField(max_length=32, required=False, allow_blank=True, validators=[validate_unit_of_measure])
    notes = serializers.CharField(required=False, allow_blank=True, validators=[validate_line_note])

    class Meta:
        model = PurchaseRequestLine
        fields = (
            "id",
            "purchase_request",
            "product",
            "product_sku",
            "product_name",
            "unit_of_measure",
            "quantity",
            "estimated_unit_price",
            "line_total",
            "position",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "line_total", "created_at", "updated_at")