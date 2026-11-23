from rest_framework import serializers

from apps.accounts.constants import MFAType
from apps.accounts.models.mfa import MFADevice


class MFADeviceSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(read_only=True)
    tenant_id = serializers.UUIDField(read_only=True)
    is_confirmed = serializers.BooleanField(read_only=True)

    class Meta:
        model = MFADevice
        fields = (
            "id",
            "user_id",
            "tenant_id",
            "mfa_type",
            "name",
            "is_primary",
            "is_active",
            "is_confirmed",
            "confirmed_at",
            "last_used_at",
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
            "user_id": str(instance.user_id),
            "tenant_id": str(instance.tenant_id),
            "mfa_type": instance.mfa_type,
            "name": instance.name,
            "is_primary": instance.is_primary,
            "is_active": instance.is_active,
            "confirmed_at": instance.confirmed_at.isoformat() if instance.confirmed_at else None,
        }


class MFAEnableStartSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, required=False, default="Authenticator")


class MFAEnableConfirmSerializer(serializers.Serializer):
    device_id = serializers.UUIDField()
    code = serializers.CharField(min_length=6, max_length=10)


class MFADisableSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class MFABackupCodesSerializer(serializers.Serializer):
    backup_codes = serializers.ListField(child=serializers.CharField(), read_only=True)
    device_id = serializers.UUIDField(read_only=True)


class MFALoginTokenSerializer(serializers.Serializer):
    mfa_token = serializers.CharField()
    code = serializers.CharField(min_length=6, max_length=10)