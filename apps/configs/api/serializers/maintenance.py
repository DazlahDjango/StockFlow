from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import MaintenanceOperation, MaintenanceWindow, PlatformLock


class MaintenanceWindowSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    scope = serializers.CharField(max_length=16)
    module = serializers.PrimaryKeyRelatedField(read_only=True)
    module_label = serializers.CharField(source="module.app_label", read_only=True, allow_null=True)
    status = serializers.CharField(read_only=True)
    starts_at = serializers.DateTimeField(required=True)
    ends_at = serializers.DateTimeField(required=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    ended_at = serializers.DateTimeField(read_only=True, allow_null=True)
    cancel_reason = serializers.CharField(read_only=True)
    reason = serializers.CharField(required=False, allow_blank=True)
    created_by = serializers.CharField(read_only=True)
    metadata = serializers.JSONField(required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = MaintenanceWindow
        fields = ("id", "scope", "module", "module_label", "status", "starts_at", "ends_at", "started_at", "ended_at", "cancel_reason", "reason", "created_by", "metadata", "created_at", "updated_at")

    def validate(self, attrs):
        if attrs.get("starts_at") and attrs.get("ends_at") and attrs["ends_at"] <= attrs["starts_at"]:
            raise serializers.ValidationError("ends_at must be after starts_at.")
        return attrs


class MaintenanceWindowCreateSerializer(serializers.Serializer):
    scope = serializers.ChoiceField(choices=(("system", "system"), ("module", "module"), ("database", "database"), ("storage", "storage")))
    module_id = serializers.IntegerField(required=False, allow_null=True)
    starts_at = serializers.DateTimeField(required=True)
    ends_at = serializers.DateTimeField(required=True)
    reason = serializers.CharField(required=False, allow_blank=True, max_length=2048)

    def validate(self, attrs):
        if attrs["ends_at"] <= attrs["starts_at"]:
            raise serializers.ValidationError("ends_at must be after starts_at.")
        return attrs


class MaintenanceWindowCancelSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=2048, required=False, allow_blank=True)


class SystemMaintenanceEnterSerializer(serializers.Serializer):
    duration_minutes = serializers.IntegerField(min_value=1, max_value=1440, required=False, default=60)
    reason = serializers.CharField(max_length=2048, required=False, allow_blank=True)


class MaintenanceOperationSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    window = serializers.PrimaryKeyRelatedField(read_only=True)
    scope = serializers.CharField(read_only=True)
    module = serializers.PrimaryKeyRelatedField(read_only=True)
    module_label = serializers.CharField(source="module.app_label", read_only=True, allow_null=True)
    operation_type = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    priority_rank = serializers.IntegerField(read_only=True)
    scheduled_at = serializers.DateTimeField(read_only=True, allow_null=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    timeout_at = serializers.DateTimeField(read_only=True, allow_null=True)
    outcome = serializers.CharField(read_only=True)
    error_message = serializers.CharField(read_only=True)
    details = serializers.JSONField(read_only=True)
    created_by = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = MaintenanceOperation
        fields = ("id", "window", "scope", "module", "module_label", "operation_type", "status", "priority_rank", "scheduled_at", "started_at", "completed_at", "timeout_at", "outcome", "error_message", "details", "created_by", "created_at", "updated_at")


class PlatformLockSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=128)
    scope = serializers.CharField(max_length=16)
    module = serializers.PrimaryKeyRelatedField(read_only=True)
    holder = serializers.CharField(max_length=128)
    is_held = serializers.BooleanField(read_only=True)
    acquired_at = serializers.DateTimeField(read_only=True)
    expires_at = serializers.DateTimeField(read_only=True)
    released_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = PlatformLock
        fields = ("id", "name", "scope", "module", "holder", "is_held", "acquired_at", "expires_at", "released_at", "created_at", "updated_at")


class LockAcquireSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128)
    scope = serializers.ChoiceField(choices=(("system", "system"), ("module", "module"), ("database", "database"), ("storage", "storage")))
    holder = serializers.CharField(max_length=128)
    ttl_seconds = serializers.IntegerField(min_value=1, max_value=86400, required=False, default=7200)
    module_id = serializers.IntegerField(required=False, allow_null=True)


class LockExtendSerializer(serializers.Serializer):
    ttl_seconds = serializers.IntegerField(min_value=1, max_value=86400)