from rest_framework import serializers

from apps.accounts.api.serializers.permission import PermissionSerializer
from apps.accounts.constants import UserType
from apps.accounts.models.role import Role


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_codes = serializers.ListField(child=serializers.CharField(), write_only=True, required=False)
    tenant_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = Role
        fields = (
            "id",
            "tenant_id",
            "code",
            "name",
            "description",
            "user_type",
            "is_system",
            "is_default",
            "is_active",
            "permissions",
            "permission_codes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "tenant_id", "is_system", "created_at", "updated_at")

    def validate_code(self, value):
        if not value:
            raise serializers.ValidationError("Code is required.")
        return value.strip().lower().replace(" ", "_")

    @staticmethod
    def snapshot(instance):
        if instance is None:
            return None
        return {
            "id": str(instance.id),
            "tenant_id": str(instance.tenant_id),
            "code": instance.code,
            "name": instance.name,
            "user_type": instance.user_type,
            "is_system": instance.is_system,
            "is_default": instance.is_default,
            "is_active": instance.is_active,
            "permission_codes": list(instance.permissions.values_list("code", flat=True)) if hasattr(instance, "permissions") else [],
        }