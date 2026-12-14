# apps/reporting/api/serializers/sales_summary.py
from rest_framework import serializers

__all__ = ["SalesSummarySerializer", "SalesPipelineSerializer"]


class SalesSummarySerializer(serializers.Serializer):
    orders = serializers.DictField(read_only=True)
    approvals = serializers.DictField(read_only=True)
    cancellations = serializers.DictField(read_only=True)
    reservations = serializers.DictField(read_only=True)
    fulfilments = serializers.DictField(read_only=True)
    dispatches = serializers.DictField(read_only=True)
    returns = serializers.DictField(read_only=True)
    customers = serializers.DictField(read_only=True)


class SalesPipelineSerializer(serializers.Serializer):
    orders_by_status = serializers.ListField(read_only=True)
    fulfilments_by_status = serializers.ListField(read_only=True)
    dispatches_by_status = serializers.ListField(read_only=True)
    returns_by_status = serializers.ListField(read_only=True)
    reservations_by_status = serializers.ListField(read_only=True)