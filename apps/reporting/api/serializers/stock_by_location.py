# apps/reporting/api/serializers/stock_by_location.py
from rest_framework import serializers

__all__ = ["StockByLocationSerializer", "StockByLocationRowSerializer"]


class StockByLocationRowSerializer(serializers.Serializer):
    warehouse_id = serializers.CharField(read_only=True, allow_null=True)
    warehouse_name = serializers.CharField(read_only=True)
    total_on_hand = serializers.CharField(read_only=True)
    total_reserved = serializers.CharField(read_only=True)
    share_pct = serializers.FloatField(read_only=True)


class StockByLocationSerializer(serializers.Serializer):
    rows = StockByLocationRowSerializer(many=True, read_only=True)