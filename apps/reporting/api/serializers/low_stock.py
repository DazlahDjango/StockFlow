# apps/reporting/api/serializers/low_stock.py
from rest_framework import serializers

__all__ = ["LowStockSerializer", "LowStockRowSerializer"]


class LowStockRowSerializer(serializers.Serializer):
    product_id = serializers.CharField(read_only=True)
    product_name = serializers.CharField(read_only=True)
    sku = serializers.CharField(read_only=True)
    warehouse_id = serializers.CharField(read_only=True)
    warehouse_name = serializers.CharField(read_only=True)
    current_quantity = serializers.CharField(read_only=True)
    reorder_threshold = serializers.CharField(read_only=True)


class LowStockSerializer(serializers.Serializer):
    threshold = serializers.CharField(read_only=True)
    rows = LowStockRowSerializer(many=True, read_only=True)