# apps/sales/api/serializers/sales_order_line.py

from rest_framework import serializers

from apps.sales.api.serializers.base import TenantScopedSerializerMixin
from apps.sales.constants import DiscountType, SalesOrderLineStatus
from apps.sales.models import SalesOrderLine

__all__ = [
    "SalesOrderLineListSerializer",
    "SalesOrderLineDetailSerializer",
    "SalesOrderLineCreateSerializer",
    "SalesOrderLineUpdateSerializer",
    "SalesOrderLineReorderSerializer",
]


class SalesOrderLineListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = SalesOrderLine
        fields = (
            "id",
            "order_id",
            "position",
            "product_id",
            "product_variant_id",
            "sku",
            "product_name",
            "unit_of_measure_id",
            "warehouse_id",
            "status",
            "status_display",
            "quantity_ordered",
            "quantity_reserved",
            "quantity_fulfilled",
            "quantity_dispatched",
            "quantity_returned",
            "quantity_backordered",
            "unit_price",
            "discount_type",
            "discount_percent",
            "discount_amount",
            "tax_rate",
            "tax_amount",
            "subtotal",
            "total_amount",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class SalesOrderLineDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = SalesOrderLine
        fields = (
            "id",
            "tenant_id",
            "order_id",
            "position",
            "product_id",
            "product_variant_id",
            "sku",
            "product_name",
            "unit_of_measure_id",
            "warehouse_id",
            "status",
            "quantity_ordered",
            "quantity_reserved",
            "quantity_fulfilled",
            "quantity_dispatched",
            "quantity_returned",
            "quantity_backordered",
            "unit_price",
            "discount_type",
            "discount_percent",
            "discount_amount",
            "tax_rate",
            "tax_amount",
            "subtotal",
            "total_amount",
            "unit_cost",
            "notes",
            "metadata",
            "created_at",
            "updated_at",
            "created_by_id",
            "updated_by_id",
        )
        read_only_fields = fields


class SalesOrderLineCreateSerializer(serializers.Serializer):
    sku = serializers.CharField(max_length=128)
    product_id = serializers.IntegerField(required=False, allow_null=True)
    product_variant_id = serializers.IntegerField(required=False, allow_null=True)
    product_name = serializers.CharField(required=False, allow_blank=True, max_length=255)
    unit_of_measure_id = serializers.IntegerField(required=False, allow_null=True)
    warehouse_id = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=3)
    unit_price = serializers.DecimalField(max_digits=18, decimal_places=4)
    discount_type = serializers.ChoiceField(choices=DiscountType.choices, required=False, default=DiscountType.NONE)
    discount_percent = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, default=0)
    tax_rate = serializers.DecimalField(max_digits=8, decimal_places=4, required=False, default=0)
    unit_cost = serializers.DecimalField(max_digits=18, decimal_places=4, required=False)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)
    metadata = serializers.DictField(required=False)


class SalesOrderLineUpdateSerializer(serializers.Serializer):
    quantity = serializers.DecimalField(max_digits=18, decimal_places=3, required=False)
    unit_price = serializers.DecimalField(max_digits=18, decimal_places=4, required=False)
    discount_type = serializers.ChoiceField(choices=DiscountType.choices, required=False)
    discount_percent = serializers.DecimalField(max_digits=6, decimal_places=2, required=False)
    tax_rate = serializers.DecimalField(max_digits=8, decimal_places=4, required=False)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)
    metadata = serializers.DictField(required=False)


class SalesOrderLineReorderSerializer(serializers.Serializer):
    line_ids = serializers.ListField(child=serializers.IntegerField(), allow_empty=False)

    def validate_line_ids(self, value):
        if len(value) != len(set(value)):
            raise serializers.ValidationError("Duplicate line ids in payload.")
        return value