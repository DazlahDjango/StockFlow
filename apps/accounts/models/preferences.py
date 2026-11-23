import uuid

from django.conf import settings
from django.db import models

from apps.accounts.constants import NotificationCategory, NotificationChannel
from apps.accounts.managers.preferences import UserPreferencesManager
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.timestamped import TimeStampedModel


class UserPreferences(TimeStampedModel, SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="preferences")
    language = models.CharField(max_length=16, default="en")
    timezone = models.CharField(max_length=64, default="UTC")
    theme = models.CharField(max_length=16, default="system")
    date_format = models.CharField(max_length=32, default="YYYY-MM-DD")
    time_format = models.CharField(max_length=16, default="24h")
    enabled_channels = models.JSONField(default=list, blank=True)
    enabled_categories = models.JSONField(default=list, blank=True)
    security_alerts = models.BooleanField(default=True)
    marketing_opt_in = models.BooleanField(default=False)
    digest_frequency = models.CharField(max_length=16, default="daily")
    metadata = models.JSONField(default=dict, blank=True)

    objects = UserPreferencesManager()
    all_objects = UserPreferencesManager()

    class Meta:
        db_table = "accounts_user_preferences"
        verbose_name = "User Preferences"
        verbose_name_plural = "User Preferences"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user"]),
        ]

    def __str__(self):
        return f"Preferences<{self.user_id}>"

    def default_channels(self):
        return [NotificationChannel.EMAIL, NotificationChannel.IN_APP]

    def default_categories(self):
        return [NotificationCategory.SECURITY, NotificationCategory.ACCOUNT]