from rest_framework import serializers

__all__ = ["MovementHistoryEntrySerializer", "BalanceExplanationSerializer"]


class MovementHistoryEntrySerializer(serializers.Serializer):
    movement_id = serializers.CharField()
    movement_type = serializers.CharField()
    direction = serializers.CharField()
    quantity = serializers.CharField()
    reference_type = serializers.CharField()
    reference_id = serializers.CharField()
    occurred_at = serializers.CharField()
    reason_id = serializers.CharField(allow_blank=True)
    note = serializers.CharField(allow_blank=True)


class BalanceExplanationSerializer(serializers.Serializer):
    product_id = serializers.CharField()
    warehouse_id = serializers.CharField()
    final_balance = serializers.CharField()
    steps = MovementHistoryEntrySerializer(many=True)