# apps/reporting/api/serializers/purchase_order_summary.py
from rest_framework import serializers

__all__ = ["PurchaseOrderSummarySerializer", "PurchaseOrderSummarySegmentSerializer"]


class PurchaseOrderSummarySegmentSerializer(serializers.Serializer):
    status = serializers.CharField(read_only=True)
    count = serializers.IntegerField(read_only=True)
    pct = serializers.FloatField(read_only=True)


class PurchaseOrderSummarySerializer(serializers.Serializer):
    total = serializers.IntegerField(read_only=True)
    segments = PurchaseOrderSummarySegmentSerializer(many=True, read_only=True)
    days = serializers.IntegerField(read_only=True)