from rest_framework import serializers

from apps.procurement.models import PurchaseOrderLine
from apps.procurement.validators import (
    validate_line_note,
    validate_order_line_discount_percent,
    validate_order_line_quantity,
    validate_order_line_tax_percent,
    validate_order_line_unit_price,
    validate_product_sku,
    validate_unit_of_measure,
)


class PurchaseOrderLineSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    purchase_order = serializers.PrimaryKeyRelatedField(read_only=True)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4, validators=[validate_order_line_quantity])
    received_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)
    unit_price = serializers.DecimalField(max_digits=18, decimal_places=4, required=False, validators=[validate_order_line_unit_price])
    discount_percent = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, validators=[validate_order_line_discount_percent])
    tax_percent = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, validators=[validate_order_line_tax_percent])
    line_total = serializers.DecimalField(max_digits=20, decimal_places=4, read_only=True)
    outstanding_quantity = serializers.SerializerMethodField()
    product_sku = serializers.CharField(max_length=64, required=False, allow_blank=True, validators=[validate_product_sku])
    unit_of_measure = serializers.CharField(max_length=32, required=False, allow_blank=True, validators=[validate_unit_of_measure])
    notes = serializers.CharField(required=False, allow_blank=True, validators=[validate_line_note])

    class Meta:
        model = PurchaseOrderLine
        fields = (
            "id",
            "purchase_order",
            "product",
            "product_sku",
            "product_name",
            "unit_of_measure",
            "quantity",
            "received_quantity",
            "outstanding_quantity",
            "unit_price",
            "discount_percent",
            "tax_percent",
            "line_total",
            "position",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "received_quantity", "outstanding_quantity", "line_total", "created_at", "updated_at")

    def get_outstanding_quantity(self, obj):
        from decimal import Decimal
        quantity = Decimal(obj.quantity or 0)
        received = Decimal(obj.received_quantity or 0)
        outstanding = quantity - received
        return str(outstanding if outstanding > 0 else Decimal("0"))