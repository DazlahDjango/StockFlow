# apps/reporting/api/serializers/supplier_summary.py
from rest_framework import serializers

__all__ = ["SupplierSummarySerializer", "SupplierPerformanceSerializer"]


class SupplierSummarySerializer(serializers.Serializer):
    suppliers = serializers.DictField(read_only=True)
    documents = serializers.DictField(read_only=True)
    quotas = serializers.DictField(read_only=True)
    audit = serializers.DictField(read_only=True)
    lifecycle = serializers.ListField(read_only=True)


class SupplierPerformanceSerializer(serializers.Serializer):
    lead_time = serializers.ListField(read_only=True)
    fulfillment_rate = serializers.DictField(read_only=True)
    performance = serializers.ListField(read_only=True)
    references = serializers.DictField(read_only=True)