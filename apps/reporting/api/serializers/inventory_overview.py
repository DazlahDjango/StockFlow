# apps/reporting/api/serializers/inventory_overview.py
from rest_framework import serializers

__all__ = ["InventoryOverviewSerializer", "InventoryOverviewPointSerializer"]


class InventoryOverviewPointSerializer(serializers.Serializer):
    date = serializers.CharField(read_only=True, allow_null=True)
    warehouse_id = serializers.CharField(read_only=True, allow_null=True)
    product_id = serializers.CharField(read_only=True, allow_null=True)
    opening = serializers.CharField(read_only=True)
    stock_in = serializers.CharField(read_only=True)
    stock_out = serializers.CharField(read_only=True)
    closing = serializers.CharField(read_only=True)


class InventoryOverviewSerializer(serializers.Serializer):
    source = serializers.ChoiceField(choices=("snapshot", "live"), read_only=True)
    series = InventoryOverviewPointSerializer(many=True, read_only=True)
    days = serializers.IntegerField(read_only=True)