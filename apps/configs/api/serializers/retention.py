from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import RetentionPolicy, RetentionRun
from apps.configs.validators import validate_retention_policy


class RetentionPolicySerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=128)
    strategy = serializers.CharField(max_length=16)
    backup_type = serializers.CharField(max_length=16, allow_blank=True, required=False)
    target_tenant_id = serializers.CharField(max_length=64, allow_blank=True, required=False)
    values = serializers.JSONField(required=True)
    minimum_retention_days = serializers.IntegerField(min_value=0, required=False)
    is_enabled = serializers.BooleanField(required=False)
    is_primary = serializers.BooleanField(required=False)
    is_legal_hold = serializers.BooleanField(required=False)
    priority = serializers.IntegerField(required=False)
    next_run_at = serializers.DateTimeField(required=False, allow_null=True)
    metadata = serializers.JSONField(required=False)
    is_deleted = serializers.BooleanField(read_only=True)
    deleted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = RetentionPolicy
        fields = ("id", "name", "strategy", "backup_type", "target_tenant_id", "values", "minimum_retention_days", "is_enabled", "is_primary", "is_legal_hold", "priority", "next_run_at", "metadata", "is_deleted", "deleted_at", "created_at", "updated_at")

    def validate(self, attrs):
        strategy = attrs.get("strategy") or getattr(self.instance, "strategy", "")
        values = attrs.get("values") or getattr(self.instance, "values", {})
        if strategy and values:
            validate_retention_policy(strategy, values)
        return attrs


class RetentionRunSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    policy = serializers.PrimaryKeyRelatedField(read_only=True)
    policy_name = serializers.CharField(source="policy.name", read_only=True)
    status = serializers.CharField(read_only=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    deleted_count = serializers.IntegerField(read_only=True)
    error_count = serializers.IntegerField(read_only=True)
    error_message = serializers.CharField(read_only=True)
    details = serializers.JSONField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = RetentionRun
        fields = ("id", "policy", "policy_name", "status", "started_at", "completed_at", "deleted_count", "error_count", "error_message", "details", "created_at", "updated_at")


class RetentionApplySerializer(serializers.Serializer):
    policy_id = serializers.IntegerField(required=False)
    dry_run = serializers.BooleanField(required=False, default=False)