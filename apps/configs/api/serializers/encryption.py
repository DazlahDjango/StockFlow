from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import EncryptionKey, KeyProviderConfig, KeyRotation, KeyVersion


class KeyProviderConfigSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=128)
    provider_type = serializers.CharField(max_length=32)
    is_enabled = serializers.BooleanField(required=False)
    is_primary = serializers.BooleanField(required=False)
    priority = serializers.IntegerField(required=False)
    is_healthy = serializers.BooleanField(read_only=True)
    last_checked_at = serializers.DateTimeField(read_only=True, allow_null=True)
    last_error = serializers.CharField(read_only=True)
    tenant_id = serializers.CharField(max_length=64, allow_blank=True, required=False)
    supported_purposes = serializers.ListField(child=serializers.CharField(), required=False)
    metadata = serializers.JSONField(required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = KeyProviderConfig
        fields = ("id", "name", "provider_type", "is_enabled", "is_primary", "priority", "is_healthy", "last_checked_at", "last_error", "tenant_id", "supported_purposes", "metadata", "created_at", "updated_at")


class KeyProviderConfigCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128)
    provider_type = serializers.ChoiceField(choices=(("local_crypto", "local_crypto"), ("aws_kms", "aws_kms"), ("gcp_kms", "gcp_kms"), ("azure_kv", "azure_kv"), ("vault", "vault")))
    credentials = serializers.JSONField(required=False, default=dict)
    options = serializers.JSONField(required=False, default=dict)
    supported_purposes = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    is_enabled = serializers.BooleanField(required=False, default=True)
    is_primary = serializers.BooleanField(required=False, default=False)
    priority = serializers.IntegerField(required=False, default=100)
    tenant_id = serializers.CharField(max_length=64, required=False, allow_blank=True, default="")
    metadata = serializers.JSONField(required=False, default=dict)


class EncryptionKeySerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    purpose = serializers.CharField(read_only=True)
    algorithm = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    provider_config = serializers.PrimaryKeyRelatedField(read_only=True)
    provider_config_name = serializers.CharField(source="provider_config.name", read_only=True, allow_null=True)
    external_key_id = serializers.CharField(read_only=True)
    tenant_id = serializers.CharField(read_only=True)
    expires_at = serializers.DateTimeField(read_only=True, allow_null=True)
    next_rotation_at = serializers.DateTimeField(read_only=True, allow_null=True)
    retired_at = serializers.DateTimeField(read_only=True, allow_null=True)
    compromised_at = serializers.DateTimeField(read_only=True, allow_null=True)
    destroyed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    compromise_reason = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = EncryptionKey
        fields = ("id", "name", "purpose", "algorithm", "status", "provider_config", "provider_config_name", "external_key_id", "tenant_id", "expires_at", "next_rotation_at", "retired_at", "compromised_at", "destroyed_at", "compromise_reason", "created_at", "updated_at")


class EncryptionKeyCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128)
    purpose = serializers.ChoiceField(choices=(("backup", "backup"), ("config", "config"), ("credential", "credential"), ("field", "field"), ("master", "master"), ("dek", "dek"), ("kek", "kek")))
    algorithm = serializers.ChoiceField(choices=(("aes_256_gcm", "aes_256_gcm"), ("fernet", "fernet"), ("chacha20_poly1305", "chacha20_poly1305")), required=False, default="aes_256_gcm")
    provider_config_id = serializers.IntegerField(required=False, allow_null=True)
    tenant_id = serializers.CharField(max_length=64, required=False, allow_blank=True, default="")
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    next_rotation_at = serializers.DateTimeField(required=False, allow_null=True)


class KeyRotationTriggerSerializer(serializers.Serializer):
    trigger = serializers.ChoiceField(choices=(("scheduled", "scheduled"), ("manual", "manual"), ("expiry", "expiry"), ("compromise", "compromise"), ("policy", "policy")), required=False, default="manual")


class KeyCompromiseSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=2048, required=True)


class KeyVersionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    encryption_key = serializers.PrimaryKeyRelatedField(read_only=True)
    version_number = serializers.IntegerField(read_only=True)
    key_check_value = serializers.SerializerMethodField()
    is_active = serializers.BooleanField(read_only=True)
    is_compromised = serializers.BooleanField(read_only=True)
    retired_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = KeyVersion
        fields = ("id", "encryption_key", "version_number", "key_check_value", "is_active", "is_compromised", "retired_at", "created_at", "updated_at")

    def get_key_check_value(self, obj) -> str:
        value = obj.key_check_value or ""
        if len(value) <= 4:
            return value
        return value[:2] + "*" * (len(value) - 4) + value[-2:]


class KeyRotationSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    encryption_key = serializers.PrimaryKeyRelatedField(read_only=True)
    trigger = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    new_version = serializers.PrimaryKeyRelatedField(read_only=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    rewrap_required = serializers.BooleanField(read_only=True)
    rewrap_completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    error_message = serializers.CharField(read_only=True)
    details = serializers.JSONField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = KeyRotation
        fields = ("id", "encryption_key", "trigger", "status", "new_version", "started_at", "completed_at", "rewrap_required", "rewrap_completed_at", "error_message", "details", "created_at", "updated_at")


class WrapSecretSerializer(serializers.Serializer):
    plaintext = serializers.CharField()
    purpose = serializers.CharField(max_length=32)
    tenant_id = serializers.CharField(max_length=64, required=False, allow_blank=True, default="")


class UnwrapSecretSerializer(serializers.Serializer):
    blob = serializers.JSONField()