from rest_framework import serializers

from apps.accounts.models.permission import Permission


class PermissionSerializer(serializers.ModelSerializer):
    tenant_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = Permission
        fields = (
            "id",
            "tenant_id",
            "code",
            "name",
            "description",
            "resource",
            "action",
            "is_system",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    @staticmethod
    def snapshot(instance):
        if instance is None:
            return None
        return {
            "id": str(instance.id),
            "tenant_id": str(instance.tenant_id) if instance.tenant_id else None,
            "code": instance.code,
            "resource": instance.resource,
            "action": instance.action,
            "is_system": instance.is_system,
            "is_active": instance.is_active,
        }