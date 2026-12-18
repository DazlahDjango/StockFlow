from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import DatabaseInspectionSnapshot, DatabaseOperation


class DatabaseOperationSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    operation_type = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    is_destructive = serializers.BooleanField(read_only=True)
    pre_operation_backup = serializers.PrimaryKeyRelatedField(read_only=True)
    parameters = serializers.JSONField(read_only=True)
    result_json = serializers.JSONField(read_only=True)
    error_message = serializers.CharField(read_only=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    timeout_at = serializers.DateTimeField(read_only=True, allow_null=True)
    correlation_id = serializers.CharField(read_only=True)
    created_by = serializers.CharField(read_only=True)
    metadata = serializers.JSONField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = DatabaseOperation
        fields = ("id", "operation_type", "status", "is_destructive", "pre_operation_backup", "parameters", "result_json", "error_message", "started_at", "completed_at", "timeout_at", "correlation_id", "created_by", "metadata", "created_at", "updated_at")


class DatabaseInspectionSnapshotSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    snapshot_type = serializers.CharField(read_only=True)
    payload_json = serializers.JSONField(read_only=True)
    size_bytes = serializers.IntegerField(read_only=True)
    captured_at = serializers.DateTimeField(read_only=True)
    captured_by = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = DatabaseInspectionSnapshot
        fields = ("id", "snapshot_type", "payload_json", "size_bytes", "captured_at", "captured_by", "created_at", "updated_at")


class VacuumRequestSerializer(serializers.Serializer):
    tables = serializers.ListField(child=serializers.CharField(max_length=128), required=False, allow_empty=True)
    full = serializers.BooleanField(required=False, default=False)
    analyze = serializers.BooleanField(required=False, default=False)


class AnalyzeRequestSerializer(serializers.Serializer):
    tables = serializers.ListField(child=serializers.CharField(max_length=128), required=False, allow_empty=True)


class ReindexRequestSerializer(serializers.Serializer):
    table = serializers.CharField(max_length=128, required=False, allow_blank=True)
    index = serializers.CharField(max_length=128, required=False, allow_blank=True)
    concurrently = serializers.BooleanField(required=False, default=True)

    def validate(self, attrs):
        if not attrs.get("table") and not attrs.get("index"):
            raise serializers.ValidationError("Either table or index is required.")
        return attrs


class MigrateRequestSerializer(serializers.Serializer):
    target_app = serializers.CharField(max_length=64, required=False, allow_blank=True)


class RollbackMigrationRequestSerializer(serializers.Serializer):
    app_label = serializers.CharField(max_length=64)
    migration_name = serializers.CharField(max_length=128)


class InspectionRequestSerializer(serializers.Serializer):
    section = serializers.CharField(max_length=32, required=False)
    limit = serializers.IntegerField(min_value=1, max_value=500, required=False)