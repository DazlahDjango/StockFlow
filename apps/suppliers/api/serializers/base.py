# apps/suppliers/api/serializers/base.py

from rest_framework import serializers

__all__ = ["SupplierBaseSerializer", "SupplierSoftDeleteSerializer", "SupplierTimestampedSerializer"]


class SupplierBaseSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    tenant_id = serializers.UUIDField(read_only=True)
    created_by_id = serializers.UUIDField(read_only=True)
    updated_by_id = serializers.UUIDField(read_only=True)


class SupplierTimestampedSerializer(SupplierBaseSerializer):
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class SupplierSoftDeleteSerializer(SupplierTimestampedSerializer):
    is_deleted = serializers.BooleanField(read_only=True)
    deleted_at = serializers.DateTimeField(read_only=True)
    deleted_by_id = serializers.UUIDField(read_only=True)