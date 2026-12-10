# apps/sales/api/serializers/return_order_line.py

from rest_framework import serializers

from apps.sales.api.serializers.base import TenantScopedSerializerMixin
from apps.sales.constants import ReturnDisposition
from apps.sales.models import ReturnOrderLine

__all__ = [
    "ReturnOrderLineListSerializer",
    "ReturnOrderLineDetailSerializer",
    "ReturnOrderLineCreateSerializer",
    "ReturnOrderLineDispositionSerializer",
]


class ReturnOrderLineListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = ReturnOrderLine
        fields = (
            "id",
            "return_order_id",
            "order_line_id",
            "position",
            "product_id",
            "sku",
            "product_name",
            "warehouse_id",
            "disposition",
            "quantity_returned",
            "quantity_processed",
            "unit_price",
            "refund_amount",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ReturnOrderLineDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = ReturnOrderLine
        fields = (
            "id",
            "tenant_id",
            "return_order_id",
            "order_line_id",
            "position",
            "product_id",
            "product_variant_id",
            "sku",
            "product_name",
            "warehouse_id",
            "disposition",
            "quantity_returned",
            "quantity_processed",
            "unit_price",
            "refund_amount",
            "restock_fee",
            "restocked_at",
            "inspected_at",
            "inspected_by_id",
            "stock_movement_id",
            "notes",
            "metadata",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ReturnOrderLineCreateSerializer(serializers.Serializer):
    order_line_id = serializers.IntegerField(required=False, allow_null=True)
    sku = serializers.CharField(max_length=128)
    product_id = serializers.IntegerField(required=False, allow_null=True)
    product_variant_id = serializers.IntegerField(required=False, allow_null=True)
    product_name = serializers.CharField(required=False, allow_blank=True, max_length=255)
    warehouse_id = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=3)
    unit_price = serializers.DecimalField(max_digits=18, decimal_places=4, required=False, default=0)
    restock_fee = serializers.DecimalField(max_digits=18, decimal_places=2, required=False, default=0)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)
    metadata = serializers.DictField(required=False)


class ReturnOrderLineDispositionSerializer(serializers.Serializer):
    disposition = serializers.ChoiceField(choices=ReturnDisposition.choices)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)