from rest_framework import serializers

from apps.accounts.constants import APIKeyScope
from apps.accounts.models.api_key import APIKey


class APIKeySerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(read_only=True)
    tenant_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = APIKey
        fields = (
            "id",
            "user_id",
            "tenant_id",
            "name",
            "prefix",
            "status",
            "scopes",
            "last_used_at",
            "last_used_ip",
            "expires_at",
            "revoked_at",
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
            "prefix": instance.prefix,
            "name": instance.name,
            "status": instance.status,
            "scopes": list(instance.scopes or []),
            "expires_at": instance.expires_at.isoformat() if instance.expires_at else None,
        }


class APIKeyCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    scopes = serializers.ListField(child=serializers.ChoiceField(choices=APIKeyScope.choices), required=False, allow_empty=True, default=list)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)

    def validate_expires_at(self, value):
        if value is None:
            return value
        from django.utils import timezone
        if value <= timezone.now():
            raise serializers.ValidationError("Expiry must be in the future.")
        return value


class APIKeyCreateResponseSerializer(serializers.Serializer):
    api_key = serializers.CharField()
    prefix = serializers.CharField()
    key_id = serializers.UUIDField()
    expires_at = serializers.DateTimeField(allow_null=True)
    name = serializers.CharField()
    scopes = serializers.ListField(child=serializers.CharField())


class APIKeyUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, required=False)
    scopes = serializers.ListField(child=serializers.ChoiceField(choices=APIKeyScope.choices), required=False)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)