# apps/reporting/api/serializers/saved_report.py
from rest_framework import serializers

from apps.reporting.constants import SAVED_REPORT_VISIBILITY_CHOICES
from apps.reporting.models import SavedReportDefinition

__all__ = ["SavedReportSerializer", "SavedReportCreateSerializer", "SavedReportUpdateSerializer", "SavedReportShareSerializer"]


class SavedReportSerializer(serializers.ModelSerializer):
    report_key = serializers.CharField(read_only=True)
    name = serializers.CharField(read_only=True)
    description = serializers.CharField(read_only=True)
    category = serializers.CharField(read_only=True)
    visibility = serializers.CharField(read_only=True)
    shared_with_roles = serializers.JSONField(read_only=True, allow_null=True)
    parameters = serializers.JSONField(read_only=True, allow_null=True)
    filters = serializers.JSONField(read_only=True, allow_null=True)
    is_default = serializers.BooleanField(read_only=True)
    run_count = serializers.IntegerField(read_only=True)
    last_run_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = SavedReportDefinition
        fields = (
            "id",
            "report_key",
            "name",
            "description",
            "category",
            "visibility",
            "shared_with_roles",
            "parameters",
            "filters",
            "is_default",
            "run_count",
            "last_run_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class SavedReportCreateSerializer(serializers.Serializer):
    report_key = serializers.CharField()
    name = serializers.CharField(max_length=128)
    description = serializers.CharField(max_length=512, required=False, allow_blank=True)
    category = serializers.CharField(max_length=64, required=False, allow_blank=True)
    visibility = serializers.ChoiceField(choices=[c[0] for c in SAVED_REPORT_VISIBILITY_CHOICES], required=False)
    parameters = serializers.JSONField(required=False, allow_null=True)
    filters = serializers.JSONField(required=False, allow_null=True)
    is_default = serializers.BooleanField(required=False)
    shared_with_roles = serializers.ListField(child=serializers.CharField(), required=False, allow_null=True)

    def validate_report_key(self, value):
        from apps.reporting.access.report_registry import ReportRegistry
        if not ReportRegistry.has(value):
            raise serializers.ValidationError(f"Unknown report key: {value!r}.")
        return value


class SavedReportUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128, required=False)
    description = serializers.CharField(max_length=512, required=False, allow_blank=True)
    category = serializers.CharField(max_length=64, required=False, allow_blank=True)
    visibility = serializers.ChoiceField(choices=[c[0] for c in SAVED_REPORT_VISIBILITY_CHOICES], required=False)
    parameters = serializers.JSONField(required=False, allow_null=True)
    filters = serializers.JSONField(required=False, allow_null=True)
    is_default = serializers.BooleanField(required=False)
    shared_with_roles = serializers.ListField(child=serializers.CharField(), required=False, allow_null=True)


class SavedReportShareSerializer(serializers.Serializer):
    roles = serializers.ListField(child=serializers.CharField(), required=False, allow_null=True, allow_empty=True)