# apps/reporting/api/serializers/stock_summary.py
from rest_framework import serializers

__all__ = ["StockSummarySerializer"]


class StockSummarySerializer(serializers.Serializer):
    stock_in = serializers.CharField(read_only=True)
    stock_out = serializers.CharField(read_only=True)
    net_change = serializers.CharField(read_only=True)
    total_stock_value = serializers.DecimalField(max_digits=18, decimal_places=4, allow_null=True, read_only=True)
    total_on_hand = serializers.CharField(read_only=True)
    total_reserved = serializers.CharField(read_only=True)
    total_available = serializers.CharField(read_only=True)
    reservation_rate_pct = serializers.FloatField(read_only=True)
    days = serializers.IntegerField(read_only=True)