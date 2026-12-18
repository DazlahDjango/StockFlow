from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import PlatformAuditEvent


class PlatformAuditEventSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    sequence = serializers.IntegerField(read_only=True)
    actor_id = serializers.CharField(read_only=True)
    actor_type = serializers.CharField(read_only=True)
    action = serializers.CharField(read_only=True)
    outcome = serializers.CharField(read_only=True)
    severity = serializers.CharField(read_only=True)
    source = serializers.CharField(read_only=True)
    target_type = serializers.CharField(read_only=True)
    target_id = serializers.CharField(read_only=True)
    correlation_id = serializers.CharField(read_only=True)
    ip = serializers.CharField(read_only=True)
    user_agent = serializers.CharField(read_only=True)
    parameters = serializers.JSONField(read_only=True)
    previous_hash = serializers.CharField(read_only=True)
    event_hash = serializers.CharField(read_only=True)
    occurred_at = serializers.DateTimeField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = PlatformAuditEvent
        fields = ("id", "sequence", "actor_id", "actor_type", "action", "outcome", "severity", "source", "target_type", "target_id", "correlation_id", "ip", "user_agent", "parameters", "previous_hash", "event_hash", "occurred_at", "created_at", "updated_at")


class AuditEventBriefSerializer(serializers.Serializer):
    sequence = serializers.IntegerField()
    action = serializers.CharField()
    outcome = serializers.CharField()
    severity = serializers.CharField()
    actor_id = serializers.CharField()
    occurred_at = serializers.DateTimeField()


class AuditChainVerifyRequestSerializer(serializers.Serializer):
    start_sequence = serializers.IntegerField(required=False, min_value=1)
    end_sequence = serializers.IntegerField(required=False, min_value=1)

    def validate(self, attrs):
        start_sequence = attrs.get("start_sequence")
        end_sequence = attrs.get("end_sequence")
        if (start_sequence is None) != (end_sequence is None):
            raise serializers.ValidationError("Both start_sequence and end_sequence must be provided together.")
        if start_sequence is not None and end_sequence < start_sequence:
            raise serializers.ValidationError("end_sequence must be greater than or equal to start_sequence.")
        return attrs


class AuditExportRequestSerializer(serializers.Serializer):
    format = serializers.ChoiceField(choices=(("json", "json"), ("csv", "csv")), required=False, default="json")
    target_type = serializers.CharField(required=False, allow_blank=True)
    target_id = serializers.CharField(required=False, allow_blank=True)
    correlation_id = serializers.CharField(required=False, allow_blank=True)
    action = serializers.CharField(required=False, allow_blank=True)
    actor_id = serializers.CharField(required=False, allow_blank=True)
    outcome = serializers.CharField(required=False, allow_blank=True)
    severity = serializers.CharField(required=False, allow_blank=True)
    since = serializers.DateTimeField(required=False, allow_null=True)
    until = serializers.DateTimeField(required=False, allow_null=True)