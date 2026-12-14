# apps/reporting/api/serializers/recent_activity.py
from rest_framework import serializers

__all__ = ["RecentActivitySerializer", "RecentActivityRowSerializer"]


class RecentActivityRowSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    source = serializers.CharField(read_only=True)
    action = serializers.CharField(read_only=True)
    target_type = serializers.CharField(read_only=True)
    target_id = serializers.CharField(read_only=True)
    actor_id = serializers.CharField(read_only=True, allow_null=True)
    occurred_at = serializers.DateTimeField(read_only=True, allow_null=True)
    summary = serializers.CharField(read_only=True)
    is_read = serializers.BooleanField(read_only=True)


class RecentActivitySerializer(serializers.Serializer):
    rows = RecentActivityRowSerializer(many=True, read_only=True)