# apps/suppliers/api/serializers/summary.py

from rest_framework import serializers

__all__ = ["SupplierSummarySerializer"]


class SupplierSummarySerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    code = serializers.CharField(read_only=True)
    name = serializers.CharField(read_only=True)
    legal_name = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    type = serializers.CharField(read_only=True)
    risk_level = serializers.CharField(read_only=True)
    is_preferred = serializers.BooleanField(read_only=True)
    is_blocked_for_procurement = serializers.BooleanField(read_only=True)
    currency = serializers.CharField(read_only=True)
    country = serializers.CharField(read_only=True)
    tags = serializers.ListField(child=serializers.CharField(), read_only=True)
    capabilities = serializers.ListField(child=serializers.CharField(), read_only=True)
    contact_count = serializers.IntegerField(read_only=True)
    address_count = serializers.IntegerField(read_only=True)
    document_count = serializers.IntegerField(read_only=True)
    bank_account_count = serializers.IntegerField(read_only=True)
    note_count = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)