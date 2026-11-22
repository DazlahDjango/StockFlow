from rest_framework import serializers


class EmptySerializer(serializers.Serializer):
    pass


class ErrorEnvelopeSerializer(serializers.Serializer):
    code = serializers.CharField(read_only=True)
    message = serializers.CharField(read_only=True)
    status = serializers.IntegerField(read_only=True)
    details = serializers.JSONField(read_only=True, required=False)


class UserSummarySerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    email = serializers.EmailField(read_only=True)
    full_name = serializers.CharField(read_only=True)


class TenantScopedSerializerMixin(serializers.Serializer):
    tenant = serializers.IntegerField(source="tenant_id", read_only=True)