# apps/reporting/api/serializers/kpi.py
from rest_framework import serializers

__all__ = ["KpiSerializer"]


class KpiSerializer(serializers.Serializer):
    total_inventory_value = serializers.DecimalField(max_digits=18, decimal_places=4, allow_null=True, read_only=True)
    total_products = serializers.IntegerField(read_only=True)
    total_stock_units = serializers.CharField(read_only=True)
    low_stock_items = serializers.IntegerField(read_only=True)
    pending_purchase_orders = serializers.IntegerField(read_only=True)
    stockout_items = serializers.IntegerField(read_only=True)
    window_days = serializers.IntegerField(read_only=True)