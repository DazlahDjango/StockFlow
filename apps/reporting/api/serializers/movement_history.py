# apps/reporting/api/serializers/movement_history.py
from rest_framework import serializers

__all__ = ["MovementHistorySerializer", "MovementSummarySerializer"]


class MovementHistorySerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    product_id = serializers.CharField(read_only=True)
    warehouse_id = serializers.CharField(read_only=True)
    movement_type = serializers.CharField(read_only=True)
    direction = serializers.CharField(read_only=True)
    reference_type = serializers.CharField(read_only=True)
    reference_id = serializers.CharField(read_only=True, allow_null=True)
    reason_id = serializers.CharField(read_only=True, allow_null=True)
    quantity = serializers.CharField(read_only=True)
    occurred_at = serializers.DateTimeField(read_only=True)


class MovementSummarySerializer(serializers.Serializer):
    movements = serializers.DictField(read_only=True)
    by_type = serializers.ListField(read_only=True)
    by_direction = serializers.ListField(read_only=True)
    by_reference_type = serializers.ListField(read_only=True)
    by_reason = serializers.ListField(read_only=True)
    volume_by_day = serializers.ListField(read_only=True)
    volume_by_warehouse = serializers.ListField(read_only=True)