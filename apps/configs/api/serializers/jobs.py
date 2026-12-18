from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import PlatformJob


class PlatformJobSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    job_type = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    priority = serializers.CharField(read_only=True)
    priority_rank = serializers.IntegerField(read_only=True)
    queue_name = serializers.CharField(read_only=True)
    worker_id = serializers.CharField(read_only=True)
    parent_job = serializers.PrimaryKeyRelatedField(read_only=True)
    target_type = serializers.CharField(read_only=True)
    target_id = serializers.CharField(read_only=True)
    module_id = serializers.IntegerField(read_only=True, allow_null=True)
    idempotency_key = serializers.CharField(read_only=True)
    correlation_id = serializers.CharField(read_only=True)
    retry_count = serializers.IntegerField(read_only=True)
    progress_percent = serializers.IntegerField(read_only=True, allow_null=True)
    scheduled_at = serializers.DateTimeField(read_only=True, allow_null=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    heartbeat_at = serializers.DateTimeField(read_only=True, allow_null=True)
    next_retry_at = serializers.DateTimeField(read_only=True, allow_null=True)
    timeout_at = serializers.DateTimeField(read_only=True, allow_null=True)
    result_json = serializers.JSONField(read_only=True)
    error_message = serializers.CharField(read_only=True)
    parameters = serializers.JSONField(read_only=True)
    metadata = serializers.JSONField(read_only=True)
    created_by = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = PlatformJob
        fields = ("id", "job_type", "status", "priority", "priority_rank", "queue_name", "worker_id", "parent_job", "target_type", "target_id", "module_id", "idempotency_key", "correlation_id", "retry_count", "progress_percent", "scheduled_at", "started_at", "completed_at", "heartbeat_at", "next_retry_at", "timeout_at", "result_json", "error_message", "parameters", "metadata", "created_by", "created_at", "updated_at")


class JobCreateSerializer(serializers.Serializer):
    job_type = serializers.CharField(max_length=32)
    priority = serializers.ChoiceField(choices=(("low", "low"), ("normal", "normal"), ("high", "high"), ("critical", "critical")), required=False, default="normal")
    queue_name = serializers.CharField(max_length=64, required=False, allow_blank=True)
    parameters = serializers.JSONField(required=False, default=dict)
    target_type = serializers.CharField(max_length=64, required=False, allow_blank=True)
    target_id = serializers.CharField(max_length=128, required=False, allow_blank=True)
    parent_job_id = serializers.IntegerField(required=False, allow_null=True)
    module_id = serializers.IntegerField(required=False, allow_null=True)
    idempotency_key = serializers.CharField(max_length=128, required=False, allow_blank=True)
    correlation_id = serializers.CharField(max_length=128, required=False, allow_blank=True)
    scheduled_at = serializers.DateTimeField(required=False, allow_null=True)
    timeout_seconds = serializers.IntegerField(min_value=1, max_value=86400, required=False, default=3600)
    metadata = serializers.JSONField(required=False, default=dict)


class JobCancelSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=2048, required=False, allow_blank=True)


class JobHeartbeatSerializer(serializers.Serializer):
    progress_percent = serializers.IntegerField(min_value=0, max_value=100, required=False, allow_null=True)