import uuid

from django.conf import settings
from django.db import models

from apps.accounts.managers.password_history import PasswordHistoryManager
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.timestamped import TimeStampedModel


class PasswordHistory(TimeStampedModel, SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="password_history")
    password_hash = models.CharField(max_length=255)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    change_reason = models.CharField(max_length=64, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = PasswordHistoryManager()
    all_objects = PasswordHistoryManager()

    class Meta:
        db_table = "accounts_password_history"
        verbose_name = "Password History"
        verbose_name_plural = "Password Histories"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self):
        return f"PasswordHistory<{self.user_id}>"