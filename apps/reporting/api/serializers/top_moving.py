# apps/reporting/api/serializers/top_moving.py
from rest_framework import serializers

__all__ = ["TopMovingSerializer", "TopMovingRowSerializer"]


class TopMovingRowSerializer(serializers.Serializer):
    rank = serializers.IntegerField(read_only=True)
    product_id = serializers.CharField(read_only=True, allow_null=True)
    product_name = serializers.CharField(read_only=True)
    sku = serializers.CharField(read_only=True)
    units_moved = serializers.CharField(read_only=True)
    movement_count = serializers.IntegerField(read_only=True)


class TopMovingSerializer(serializers.Serializer):
    days = serializers.IntegerField(read_only=True)
    rows = TopMovingRowSerializer(many=True, read_only=True)