from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import RecoveryPlan, RestoreJob, RestoreVerification


class RecoveryPlanSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=128)
    mode = serializers.CharField(max_length=16)
    target_tenant_id = serializers.CharField(max_length=64, allow_blank=True, required=False)
    preferred_backup_type = serializers.CharField(max_length=16, allow_blank=True, required=False)
    target = serializers.CharField(max_length=16, required=False)
    rto_minutes = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    rpo_minutes = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    is_enabled = serializers.BooleanField(required=False)
    is_default = serializers.BooleanField(required=False)
    is_primary = serializers.BooleanField(required=False)
    priority = serializers.IntegerField(required=False)
    pre_checks = serializers.JSONField(required=False)
    post_checks = serializers.JSONField(required=False)
    runbook_steps = serializers.JSONField(required=False)
    last_drilled_at = serializers.DateTimeField(read_only=True, allow_null=True)
    metadata = serializers.JSONField(required=False)
    is_deleted = serializers.BooleanField(read_only=True)
    deleted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = RecoveryPlan
        fields = ("id", "name", "mode", "target_tenant_id", "preferred_backup_type", "target", "rto_minutes", "rpo_minutes", "is_enabled", "is_default", "is_primary", "priority", "pre_checks", "post_checks", "runbook_steps", "last_drilled_at", "metadata", "is_deleted", "deleted_at", "created_at", "updated_at")


class RestoreJobSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    plan = serializers.PrimaryKeyRelatedField(read_only=True)
    mode = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    source_backup = serializers.PrimaryKeyRelatedField(read_only=True)
    target_tenant_id = serializers.CharField(read_only=True)
    target = serializers.CharField(read_only=True)
    target_time = serializers.DateTimeField(read_only=True, allow_null=True)
    target_database = serializers.CharField(read_only=True)
    preflight_started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    verification_started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    promoted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    timeout_at = serializers.DateTimeField(read_only=True, allow_null=True)
    error_message = serializers.CharField(read_only=True)
    details = serializers.JSONField(read_only=True)
    correlation_id = serializers.CharField(read_only=True)
    created_by = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = RestoreJob
        fields = ("id", "plan", "mode", "status", "source_backup", "target_tenant_id", "target", "target_time", "target_database", "preflight_started_at", "verification_started_at", "started_at", "completed_at", "promoted_at", "timeout_at", "error_message", "details", "correlation_id", "created_by", "created_at", "updated_at")


class RestoreVerificationSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    restore_job = serializers.PrimaryKeyRelatedField(read_only=True)
    check_name = serializers.CharField(read_only=True)
    check_type = serializers.CharField(read_only=True)
    sequence = serializers.IntegerField(read_only=True)
    passed = serializers.BooleanField(read_only=True)
    duration_ms = serializers.IntegerField(read_only=True, allow_null=True)
    detail = serializers.CharField(read_only=True)
    error_message = serializers.CharField(read_only=True)
    metadata = serializers.JSONField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = RestoreVerification
        fields = ("id", "restore_job", "check_name", "check_type", "sequence", "passed", "duration_ms", "detail", "error_message", "metadata", "created_at", "updated_at")


class FullRecoveryRequestSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField(required=False, allow_null=True)
    source_backup_id = serializers.IntegerField(required=False, allow_null=True)
    target = serializers.ChoiceField(choices=(("production", "production"), ("staging", "staging"), ("scratch", "scratch")), required=False, default="staging")
    target_database = serializers.CharField(required=False, allow_blank=True, max_length=128)
    execute = serializers.BooleanField(required=False, default=True)


class PitrRecoveryRequestSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField(required=False, allow_null=True)
    target_time = serializers.DateTimeField(required=True)
    target = serializers.ChoiceField(choices=(("production", "production"), ("staging", "staging"), ("scratch", "scratch")), required=False, default="staging")
    target_database = serializers.CharField(required=False, allow_blank=True, max_length=128)
    execute = serializers.BooleanField(required=False, default=True)


class TenantRecoveryRequestSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField(required=False, allow_null=True)
    tenant_id = serializers.CharField(max_length=64)
    source_backup_id = serializers.IntegerField()
    target_database = serializers.CharField(required=False, allow_blank=True, max_length=128)
    execute = serializers.BooleanField(required=False, default=True)


class DrDrillRequestSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField(required=False, allow_null=True)