from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import StorageBackend, StorageBackendHealth
from apps.configs.validators import validate_storage_backend_name, validate_storage_backend_type, validate_storage_uri


class StorageBackendSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=128)
    backend_type = serializers.CharField(max_length=16)
    status = serializers.CharField(read_only=True)
    uri = serializers.CharField(max_length=1024)
    bucket = serializers.CharField(max_length=128, allow_blank=True, required=False)
    region = serializers.CharField(max_length=64, allow_blank=True, required=False)
    endpoint_url = serializers.CharField(max_length=512, allow_blank=True, required=False)
    has_credentials = serializers.SerializerMethodField()
    is_enabled = serializers.BooleanField(required=False)
    is_primary = serializers.BooleanField(required=False)
    priority = serializers.IntegerField(required=False)
    consecutive_failures = serializers.IntegerField(read_only=True)
    last_error = serializers.CharField(read_only=True)
    last_checked_at = serializers.DateTimeField(read_only=True, allow_null=True)
    metadata = serializers.JSONField(required=False)
    is_deleted = serializers.BooleanField(read_only=True)
    deleted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = StorageBackend
        fields = ("id", "name", "backend_type", "status", "uri", "bucket", "region", "endpoint_url", "has_credentials", "is_enabled", "is_primary", "priority", "consecutive_failures", "last_error", "last_checked_at", "metadata", "is_deleted", "deleted_at", "created_at", "updated_at")

    def validate_name(self, value):
        validate_storage_backend_name(value)
        return value

    def validate_backend_type(self, value):
        validate_storage_backend_type(value)
        return value

    def validate(self, attrs):
        backend_type = attrs.get("backend_type") or getattr(self.instance, "backend_type", "")
        uri = attrs.get("uri") or getattr(self.instance, "uri", "")
        if backend_type and uri:
            validate_storage_uri(uri, backend_type)
        return attrs

    def get_has_credentials(self, obj) -> bool:
        return bool(obj.encrypted_credentials)


class StorageBackendCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128)
    backend_type = serializers.ChoiceField(choices=(("local", "local"), ("s3", "s3"), ("gcs", "gcs"), ("azure", "azure"), ("nfs", "nfs"), ("tape", "tape")))
    uri = serializers.CharField(max_length=1024)
    bucket = serializers.CharField(max_length=128, required=False, allow_blank=True)
    region = serializers.CharField(max_length=64, required=False, allow_blank=True)
    endpoint_url = serializers.CharField(max_length=512, required=False, allow_blank=True)
    credentials = serializers.JSONField(required=False, default=dict)
    is_enabled = serializers.BooleanField(required=False, default=True)
    is_primary = serializers.BooleanField(required=False, default=False)
    priority = serializers.IntegerField(required=False, default=100)
    metadata = serializers.JSONField(required=False, default=dict)

    def validate_name(self, value):
        validate_storage_backend_name(value)
        return value

    def validate(self, attrs):
        validate_storage_uri(attrs["uri"], attrs["backend_type"])
        return attrs


class StorageBackendUpdateSerializer(serializers.Serializer):
    uri = serializers.CharField(max_length=1024, required=False)
    bucket = serializers.CharField(max_length=128, required=False, allow_blank=True)
    region = serializers.CharField(max_length=64, required=False, allow_blank=True)
    endpoint_url = serializers.CharField(max_length=512, required=False, allow_blank=True)
    credentials = serializers.JSONField(required=False)
    is_enabled = serializers.BooleanField(required=False)
    is_primary = serializers.BooleanField(required=False)
    priority = serializers.IntegerField(required=False)
    metadata = serializers.JSONField(required=False)


class StorageBackendHealthSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    storage_backend = serializers.PrimaryKeyRelatedField(read_only=True)
    storage_backend_name = serializers.CharField(source="storage_backend.name", read_only=True)
    status = serializers.CharField(read_only=True)
    previous_status = serializers.CharField(read_only=True)
    state_changed = serializers.BooleanField(read_only=True)
    latency_ms = serializers.IntegerField(read_only=True, allow_null=True)
    error_message = serializers.CharField(read_only=True)
    checked_at = serializers.DateTimeField(read_only=True)
    checked_by = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = StorageBackendHealth
        fields = ("id", "storage_backend", "storage_backend_name", "status", "previous_status", "state_changed", "latency_ms", "error_message", "checked_at", "checked_by", "created_at", "updated_at")


class StorageBackendTestSerializer(serializers.Serializer):
    pass