import uuid

from django.conf import settings
from django.db import models

from apps.accounts.constants import LoginAttemptResult
from apps.accounts.managers.login_attempt import LoginAttemptManager
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.timestamped import TimeStampedModel


class LoginAttempt(TimeStampedModel, SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="login_attempts")
    email = models.EmailField(db_index=True)
    result = models.CharField(max_length=32, choices=LoginAttemptResult.choices, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True, db_index=True)
    user_agent = models.CharField(max_length=500, blank=True, default="")
    device_id = models.CharField(max_length=128, blank=True, default="")
    failure_reason = models.CharField(max_length=255, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = LoginAttemptManager()
    all_objects = LoginAttemptManager()

    class Meta:
        db_table = "accounts_login_attempt"
        verbose_name = "Login Attempt"
        verbose_name_plural = "Login Attempts"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["email", "result", "created_at"]),
            models.Index(fields=["ip_address", "result", "created_at"]),
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self):
        return f"{self.email}:{self.result}"