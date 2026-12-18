from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import HealthCheckResult, HealthProbeDefinition


class HealthProbeDefinitionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    module = serializers.PrimaryKeyRelatedField(read_only=True)
    module_label = serializers.CharField(source="module.app_label", read_only=True)
    probe_type = serializers.CharField(max_length=16)
    probe_path = serializers.CharField(max_length=255)
    interval_seconds = serializers.IntegerField(min_value=1, max_value=2592000)
    timeout_seconds = serializers.IntegerField(min_value=1)
    is_enabled = serializers.BooleanField(required=False)
    is_public_safe = serializers.BooleanField(required=False)
    next_run_at = serializers.DateTimeField(required=False, allow_null=True)
    last_run_at = serializers.DateTimeField(read_only=True)
    metadata = serializers.JSONField(required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = HealthProbeDefinition
        fields = ("id", "module", "module_label", "probe_type", "probe_path", "interval_seconds", "timeout_seconds", "is_enabled", "is_public_safe", "next_run_at", "last_run_at", "metadata", "created_at", "updated_at")


class HealthProbeDefinitionCreateSerializer(serializers.Serializer):
    module_id = serializers.IntegerField()
    probe_type = serializers.ChoiceField(choices=(("liveness", "liveness"), ("readiness", "readiness"), ("deep", "deep")))
    probe_path = serializers.CharField(max_length=255)
    interval_seconds = serializers.IntegerField(min_value=1, max_value=2592000, required=False)
    timeout_seconds = serializers.IntegerField(min_value=1, required=False)
    is_enabled = serializers.BooleanField(required=False, default=True)
    is_public_safe = serializers.BooleanField(required=False, default=False)


class HealthCheckResultSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    module = serializers.PrimaryKeyRelatedField(read_only=True)
    module_label = serializers.CharField(source="module.app_label", read_only=True)
    probe_type = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    previous_status = serializers.CharField(read_only=True)
    state_changed = serializers.BooleanField(read_only=True)
    latency_ms = serializers.IntegerField(read_only=True, allow_null=True)
    detail = serializers.CharField(read_only=True)
    error_message = serializers.CharField(read_only=True)
    checked_at = serializers.DateTimeField(read_only=True)
    checked_by = serializers.CharField(read_only=True)
    correlation_id = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = HealthCheckResult
        fields = ("id", "module", "module_label", "probe_type", "status", "previous_status", "state_changed", "latency_ms", "detail", "error_message", "checked_at", "checked_by", "correlation_id", "created_at", "updated_at")


class HealthSummarySerializer(serializers.Serializer):
    overall = serializers.CharField()
    modules_checked = serializers.IntegerField()
    counts = serializers.DictField(child=serializers.IntegerField())
    checked_at = serializers.DateTimeField()


class SystemHealthSerializer(serializers.Serializer):
    status = serializers.CharField()
    timestamp = serializers.DateTimeField()


class ReadyHealthSerializer(serializers.Serializer):
    status = serializers.CharField()
    database = serializers.CharField()
    timestamp = serializers.DateTimeField()


class DeepHealthSerializer(serializers.Serializer):
    status = serializers.CharField()
    database = serializers.CharField()
    storage = serializers.CharField()
    timestamp = serializers.DateTimeField()