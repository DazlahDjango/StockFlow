import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.accounts.constants import PasswordResetStatus
from apps.accounts.managers.password_reset import PasswordResetManager
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.timestamped import TimeStampedModel


class PasswordReset(TimeStampedModel, SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="password_resets")
    email = models.EmailField(db_index=True)
    token_hash = models.CharField(max_length=128, unique=True, db_index=True)
    status = models.CharField(max_length=16, choices=PasswordResetStatus.choices, default=PasswordResetStatus.PENDING, db_index=True)
    attempts = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField(db_index=True)
    used_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = PasswordResetManager()
    all_objects = PasswordResetManager()

    class Meta:
        db_table = "accounts_password_reset"
        verbose_name = "Password Reset"
        verbose_name_plural = "Password Resets"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["email", "status"]),
            models.Index(fields=["token_hash"]),
        ]

    def __str__(self):
        return f"PasswordReset<{self.email}:{self.status}>"

    @property
    def is_usable(self):
        return self.status == PasswordResetStatus.PENDING and self.expires_at > timezone.now()

    def mark_used(self):
        self.status = PasswordResetStatus.USED
        self.used_at = timezone.now()
        self.save(update_fields=["status", "used_at", "updated_at"])

    def mark_expired(self):
        self.status = PasswordResetStatus.EXPIRED
        self.save(update_fields=["status", "updated_at"])

    def mark_revoked(self):
        self.status = PasswordResetStatus.REVOKED
        self.save(update_fields=["status", "updated_at"])

    def increment_attempts(self):
        self.attempts += 1
        self.save(update_fields=["attempts", "updated_at"])