# apps/suppliers/api/serializers/quota.py

from rest_framework import serializers

from apps.suppliers.models import SupplierQuota

__all__ = ["SupplierQuotaDetailSerializer", "SupplierQuotaUpdateSerializer"]


class SupplierQuotaUpdateSerializer(serializers.Serializer):
    limit = serializers.IntegerField(min_value=0, required=False)
    used = serializers.IntegerField(min_value=0, required=False)


class SupplierQuotaDetailSerializer(serializers.ModelSerializer):
    remaining = serializers.IntegerField(read_only=True)
    is_exceeded = serializers.BooleanField(read_only=True)

    class Meta:
        model = SupplierQuota
        fields = ("id", "tenant_id", "key", "limit", "used", "remaining", "is_exceeded", "description", "created_at", "updated_at")
        read_only_fields = fields