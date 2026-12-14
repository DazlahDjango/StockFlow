# apps/reporting/api/serializers/export.py
from rest_framework import serializers

from apps.reporting.constants import (
    EXPORT_FORMAT_CHOICES,
    EXPORT_JOB_DEFAULT_RETENTION_DAYS,
    EXPORT_STATUS_CHOICES,
)
from apps.reporting.models import ReportExportJob

__all__ = ["ExportJobSerializer", "ExportJobCreateSerializer", "ExportJobStatusSerializer"]


class ExportJobSerializer(serializers.ModelSerializer):
    report_key = serializers.CharField(read_only=True)
    report_name = serializers.CharField(read_only=True)
    format = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    row_count = serializers.IntegerField(read_only=True)
    file_name = serializers.CharField(read_only=True)
    file_size = serializers.IntegerField(read_only=True, allow_null=True)
    content_type = serializers.CharField(read_only=True)
    error_message = serializers.CharField(read_only=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    expires_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = ReportExportJob
        fields = (
            "id",
            "report_key",
            "report_name",
            "format",
            "status",
            "row_count",
            "file_name",
            "file_size",
            "content_type",
            "error_message",
            "started_at",
            "completed_at",
            "expires_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ExportJobCreateSerializer(serializers.Serializer):
    report_key = serializers.CharField()
    format = serializers.ChoiceField(choices=[c[0] for c in EXPORT_FORMAT_CHOICES])
    params = serializers.JSONField(required=False, allow_null=True)
    retention_days = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    idempotency_key = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def validate_report_key(self, value):
        from apps.reporting.access.report_registry import ReportRegistry
        if not ReportRegistry.has(value):
            raise serializers.ValidationError(f"Unknown report key: {value!r}.")
        return value


class ExportJobStatusSerializer(serializers.Serializer):
    job_id = serializers.CharField(read_only=True)
    task_id = serializers.CharField(read_only=True, allow_blank=True)
    status = serializers.CharField(read_only=True)