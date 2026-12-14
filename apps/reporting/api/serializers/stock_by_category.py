# apps/reporting/api/serializers/stock_by_category.py
from rest_framework import serializers

__all__ = ["StockByCategorySerializer", "StockByCategoryRowSerializer"]


class StockByCategoryRowSerializer(serializers.Serializer):
    category_id = serializers.CharField(read_only=True, allow_null=True)
    category_name = serializers.CharField(read_only=True)
    quantity = serializers.CharField(read_only=True)
    share_pct = serializers.FloatField(read_only=True)


class StockByCategorySerializer(serializers.Serializer):
    rows = StockByCategoryRowSerializer(many=True, read_only=True)
    total = serializers.CharField(read_only=True)