from rest_framework import serializers

from apps.common.exceptions import TenantContextMissing


class TimestampsReadOnlyMixin(serializers.Serializer):
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    updated_by = serializers.PrimaryKeyRelatedField(read_only=True)


class SoftDeleteReadOnlyMixin(serializers.Serializer):
    is_deleted = serializers.BooleanField(read_only=True)
    deleted_at = serializers.DateTimeField(read_only=True)
    deleted_by = serializers.PrimaryKeyRelatedField(read_only=True)


class TenantScopedSerializerMixin(serializers.Serializer):
    tenant = serializers.PrimaryKeyRelatedField(read_only=True)

    def validate(self, attrs):
        attrs = super().validate(attrs)
        request = self.context.get("request")
        if request is None:
            return attrs
        tenant = getattr(request, "tenant", None)
        if tenant is None and getattr(self, "require_tenant_context", True):
            raise TenantContextMissing()
        return attrs


class AuditEventSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    tenant = serializers.PrimaryKeyRelatedField(read_only=True)
    actor = serializers.PrimaryKeyRelatedField(read_only=True)
    action = serializers.CharField(read_only=True)
    target_type = serializers.CharField(read_only=True)
    target_id = serializers.CharField(read_only=True)
    before = serializers.JSONField(read_only=True)
    after = serializers.JSONField(read_only=True)
    metadata = serializers.JSONField(read_only=True)
    actor_ip = serializers.IPAddressField(read_only=True, allow_null=True)
    user_agent = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)