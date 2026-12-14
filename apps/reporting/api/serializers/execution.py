# apps/reporting/api/serializers/execution.py
from rest_framework import serializers

__all__ = ["ReportRunSerializer", "ReportRunResponseSerializer"]


class ReportRunSerializer(serializers.Serializer):
    report_key = serializers.CharField()
    params = serializers.JSONField(required=False, allow_null=True)
    include_meta = serializers.BooleanField(required=False, default=False)

    def validate_report_key(self, value):
        from apps.reporting.access.report_registry import ReportRegistry
        if not ReportRegistry.has(value):
            raise serializers.ValidationError(f"Unknown report key: {value!r}.")
        return value

    def validate_params(self, value):
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise serializers.ValidationError("params must be a JSON object.")
        return value


class ReportRunResponseSerializer(serializers.Serializer):
    report_key = serializers.CharField(read_only=True)
    result = serializers.JSONField(read_only=True)
    meta = serializers.DictField(read_only=True, required=False)