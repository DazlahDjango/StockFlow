from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import MitigationAction, Risk, RiskAssessment, RiskSignal
from apps.configs.validators import validate_risk_scoring


class RiskSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    category = serializers.CharField(max_length=32, read_only=True)
    signal_type = serializers.CharField(read_only=True)
    title = serializers.CharField(read_only=True)
    description = serializers.CharField(read_only=True)
    likelihood = serializers.IntegerField(read_only=True)
    impact = serializers.IntegerField(read_only=True)
    score = serializers.IntegerField(read_only=True)
    severity = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    owner_id = serializers.CharField(read_only=True)
    is_auto_generated = serializers.BooleanField(read_only=True)
    mitigation_notes = serializers.CharField(read_only=True)
    review_at = serializers.DateTimeField(read_only=True, allow_null=True)
    mitigated_at = serializers.DateTimeField(read_only=True, allow_null=True)
    closed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    closure_reason = serializers.CharField(read_only=True)
    is_deleted = serializers.BooleanField(read_only=True)
    deleted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Risk
        fields = ("id", "category", "signal_type", "title", "description", "likelihood", "impact", "score", "severity", "status", "owner_id", "is_auto_generated", "mitigation_notes", "review_at", "mitigated_at", "closed_at", "closure_reason", "is_deleted", "deleted_at", "created_at", "updated_at")


class RiskCreateSerializer(serializers.Serializer):
    category = serializers.ChoiceField(choices=(("security", "security"), ("availability", "availability"), ("data_integrity", "data_integrity"), ("compliance", "compliance"), ("operational", "operational"), ("tenant_isolation", "tenant_isolation"), ("capacity", "capacity"), ("recovery", "recovery")))
    title = serializers.CharField(max_length=255)
    likelihood = serializers.IntegerField(min_value=1, max_value=5)
    impact = serializers.IntegerField(min_value=1, max_value=5)
    description = serializers.CharField(max_length=4096, required=False, allow_blank=True)
    owner_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    signal_type = serializers.CharField(max_length=64, required=False, allow_blank=True)
    review_at = serializers.DateTimeField(required=False, allow_null=True)

    def validate(self, attrs):
        validate_risk_scoring(attrs["likelihood"], attrs["impact"])
        return attrs


class RiskUpdateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, required=False)
    description = serializers.CharField(max_length=4096, required=False, allow_blank=True)
    owner_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    review_at = serializers.DateTimeField(required=False, allow_null=True)
    mitigation_notes = serializers.CharField(max_length=4096, required=False, allow_blank=True)
    likelihood = serializers.IntegerField(min_value=1, max_value=5, required=False)
    impact = serializers.IntegerField(min_value=1, max_value=5, required=False)


class RiskSignalSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    signal_type = serializers.CharField(read_only=True)
    risk = serializers.PrimaryKeyRelatedField(read_only=True)
    severity = serializers.CharField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    raised_at = serializers.DateTimeField(read_only=True)
    resolved_at = serializers.DateTimeField(read_only=True, allow_null=True)
    correlation_id = serializers.CharField(read_only=True)
    details = serializers.JSONField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = RiskSignal
        fields = ("id", "signal_type", "risk", "severity", "is_active", "raised_at", "resolved_at", "correlation_id", "details", "created_at", "updated_at")


class RiskAssessmentSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    trigger = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    overall_severity = serializers.CharField(read_only=True)
    open_risk_count = serializers.IntegerField(read_only=True)
    posture_changed = serializers.BooleanField(read_only=True)
    assessed_at = serializers.DateTimeField(read_only=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    error_message = serializers.CharField(read_only=True)
    details = serializers.JSONField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = RiskAssessment
        fields = ("id", "trigger", "status", "overall_severity", "open_risk_count", "posture_changed", "assessed_at", "completed_at", "error_message", "details", "created_at", "updated_at")


class MitigationActionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    risk = serializers.PrimaryKeyRelatedField(read_only=True)
    title = serializers.CharField(max_length=255)
    status = serializers.CharField(read_only=True)
    owner_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    due_at = serializers.DateTimeField(required=False, allow_null=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    cancelled_at = serializers.DateTimeField(read_only=True, allow_null=True)
    outcome = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = MitigationAction
        fields = ("id", "risk", "title", "status", "owner_id", "due_at", "started_at", "completed_at", "cancelled_at", "outcome", "created_at", "updated_at")


class MitigationActionCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    owner_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    due_at = serializers.DateTimeField(required=False, allow_null=True)


class RiskCloseSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=2048, required=False, allow_blank=True)