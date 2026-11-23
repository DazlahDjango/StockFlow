from rest_framework import serializers

from apps.accounts.constants import NOTIFICATION_CATEGORY_CHOICES, NOTIFICATION_CHANNEL_CHOICES
from apps.accounts.models.preferences import UserPreferences


class UserPreferencesSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = UserPreferences
        fields = (
            "id",
            "user_id",
            "language",
            "timezone",
            "theme",
            "date_format",
            "time_format",
            "enabled_channels",
            "enabled_categories",
            "security_alerts",
            "marketing_opt_in",
            "digest_frequency",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    @staticmethod
    def snapshot(instance):
        if instance is None:
            return None
        return {
            "user_id": str(instance.user_id),
            "language": instance.language,
            "timezone": instance.timezone,
            "theme": instance.theme,
            "date_format": instance.date_format,
            "time_format": instance.time_format,
            "enabled_channels": list(instance.enabled_channels or []),
            "enabled_categories": list(instance.enabled_categories or []),
            "security_alerts": instance.security_alerts,
            "marketing_opt_in": instance.marketing_opt_in,
            "digest_frequency": instance.digest_frequency,
        }


class UserPreferencesUpdateSerializer(serializers.Serializer):
    language = serializers.CharField(max_length=16, required=False)
    timezone = serializers.CharField(max_length=64, required=False)
    theme = serializers.CharField(max_length=16, required=False)
    date_format = serializers.CharField(max_length=32, required=False)
    time_format = serializers.CharField(max_length=16, required=False)
    enabled_channels = serializers.ListField(child=serializers.ChoiceField(choices=NOTIFICATION_CHANNEL_CHOICES), required=False, allow_empty=True)
    enabled_categories = serializers.ListField(child=serializers.ChoiceField(choices=NOTIFICATION_CATEGORY_CHOICES), required=False, allow_empty=True)
    security_alerts = serializers.BooleanField(required=False)
    marketing_opt_in = serializers.BooleanField(required=False)
    digest_frequency = serializers.ChoiceField(choices=("instant", "hourly", "daily", "weekly", "never"), required=False)

    def validate_timezone(self, value):
        if not value:
            return value
        from apps.accounts.validators import validate_timezone
        return validate_timezone(value)