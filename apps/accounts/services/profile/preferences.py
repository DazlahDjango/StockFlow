from django.db import transaction

from apps.accounts.constants import NOTIFICATION_CATEGORY_CHOICES, NOTIFICATION_CHANNEL_CHOICES
from apps.accounts.exceptions import ValidationError
from apps.accounts.models.preferences import UserPreferences


class UserPreferencesService:
    _EDITABLE_FIELDS = {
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
        "metadata",
    }

    @staticmethod
    def get(*, user):
        prefs, _ = UserPreferences.objects.get_or_create(user=user)
        if not prefs.enabled_channels:
            prefs.enabled_channels = [c for c, _ in NOTIFICATION_CHANNEL_CHOICES]
            prefs.save(update_fields=["enabled_channels", "updated_at"])
        if not prefs.enabled_categories:
            prefs.enabled_categories = [c for c, _ in NOTIFICATION_CATEGORY_CHOICES]
            prefs.save(update_fields=["enabled_categories", "updated_at"])
        return prefs

    @staticmethod
    def _validate_channels(values):
        allowed = {c for c, _ in NOTIFICATION_CHANNEL_CHOICES}
        cleaned = [v for v in (values or []) if v in allowed]
        if len(cleaned) != len(values or []):
            raise ValidationError(message="Unknown notification channel.", code="invalid_notification_channel", details={"allowed": sorted(allowed)})
        return cleaned

    @staticmethod
    def _validate_categories(values):
        allowed = {c for c, _ in NOTIFICATION_CATEGORY_CHOICES}
        cleaned = [v for v in (values or []) if v in allowed]
        if len(cleaned) != len(values or []):
            raise ValidationError(message="Unknown notification category.", code="invalid_notification_category", details={"allowed": sorted(allowed)})
        return cleaned

    @staticmethod
    @transaction.atomic
    def update(*, user, data, updated_by=None):
        prefs = UserPreferencesService.get(user=user)
        changed = []
        for field in UserPreferencesService._EDITABLE_FIELDS:
            if field not in data:
                continue
            value = data[field]
            if field == "enabled_channels":
                value = UserPreferencesService._validate_channels(value)
            elif field == "enabled_categories":
                value = UserPreferencesService._validate_categories(value)
            setattr(prefs, field, value)
            changed.append(field)
        if updated_by is not None:
            prefs.updated_by = updated_by
            changed.append("updated_by")
        if changed:
            prefs.save(update_fields=list(set(changed)) + ["updated_at"])
        return prefs

    @staticmethod
    @transaction.atomic
    def reset_to_defaults(*, user):
        prefs = UserPreferencesService.get(user=user)
        prefs.language = "en"
        prefs.timezone = "UTC"
        prefs.theme = "system"
        prefs.date_format = "YYYY-MM-DD"
        prefs.time_format = "24h"
        prefs.enabled_channels = [c for c, _ in NOTIFICATION_CHANNEL_CHOICES]
        prefs.enabled_categories = [c for c, _ in NOTIFICATION_CATEGORY_CHOICES]
        prefs.security_alerts = True
        prefs.marketing_opt_in = False
        prefs.digest_frequency = "daily"
        prefs.save(update_fields=["language", "timezone", "theme", "date_format", "time_format", "enabled_channels", "enabled_categories", "security_alerts", "marketing_opt_in", "digest_frequency", "updated_at"])
        return prefs

    @staticmethod
    def is_channel_enabled(*, user, channel):
        prefs = UserPreferencesService.get(user=user)
        return channel in (prefs.enabled_channels or [])

    @staticmethod
    def is_category_enabled(*, user, category):
        prefs = UserPreferencesService.get(user=user)
        return category in (prefs.enabled_categories or [])