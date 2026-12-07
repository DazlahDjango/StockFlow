# apps/suppliers/api/serializers/setting.py

from rest_framework import serializers

from apps.suppliers.constants import SupplierSettingKey
from apps.suppliers.models import SupplierSetting

__all__ = [
    "SupplierSettingBulkUpdateSerializer",
    "SupplierSettingDetailSerializer",
    "SupplierSettingUpdateSerializer",
]


class SupplierSettingUpdateSerializer(serializers.Serializer):
    value = serializers.JSONField()
    is_enabled = serializers.BooleanField(required=False)


class SupplierSettingBulkUpdateSerializer(serializers.Serializer):
    entries = serializers.ListField(child=serializers.DictField(), allow_empty=False)


class SupplierSettingDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierSetting
        fields = ("id", "tenant_id", "key", "value", "is_enabled", "description", "created_at", "updated_at")
        read_only_fields = fields