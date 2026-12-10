from rest_framework import serializers

from apps.accounts.models.session import Session


class SessionSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(read_only=True)
    tenant_id = serializers.UUIDField(read_only=True)
    is_current = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = (
            "id",
            "user_id",
            "tenant_id",
            "status",
            "revoke_reason",
            "device_id",
            "device_name",
            "device_type",
            "user_agent",
            "ip_address",
            "location",
            "issued_at",
            "last_activity_at",
            "expires_at",
            "revoked_at",
            "logged_out_at",
            "is_current",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_is_current(self, obj) -> bool:
        return str(obj.id) == str(self.context.get("session_id", ""))

    @staticmethod
    def snapshot(instance):
        if instance is None:
            return None
        return {
            "id": str(instance.id),
            "user_id": str(instance.user_id),
            "tenant_id": str(instance.tenant_id),
            "status": instance.status,
            "revoke_reason": instance.revoke_reason,
            "device_id": instance.device_id,
            "ip_address": instance.ip_address,
            "issued_at": instance.issued_at.isoformat() if instance.issued_at else None,
            "expires_at": instance.expires_at.isoformat() if instance.expires_at else None,
        }