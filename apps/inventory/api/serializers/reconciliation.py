from rest_framework import serializers

__all__ = ["InvariantViolationSerializer", "ReconciliationReportSerializer"]


class InvariantViolationSerializer(serializers.Serializer):
    code = serializers.CharField()
    balance_id = serializers.CharField()
    product_id = serializers.CharField()
    warehouse_id = serializers.CharField()
    expected = serializers.CharField()
    actual = serializers.CharField()
    details = serializers.DictField(required=False)


class ReconciliationReportSerializer(serializers.Serializer):
    tenant_id = serializers.CharField()
    total_balances = serializers.IntegerField()
    violations = InvariantViolationSerializer(many=True)
    repairable = serializers.BooleanField()