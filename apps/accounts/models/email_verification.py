import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.accounts.constants import VerificationStatus
from apps.accounts.managers.email_verification import EmailVerificationManager
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.timestamped import TimeStampedModel


class EmailVerification(TimeStampedModel, SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="email_verifications")
    email = models.EmailField(db_index=True)
    token_hash = models.CharField(max_length=128, unique=True, db_index=True)
    status = models.CharField(max_length=16, choices=VerificationStatus.choices, default=VerificationStatus.PENDING, db_index=True)
    attempts = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField(db_index=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = EmailVerificationManager()
    all_objects = EmailVerificationManager()

    class Meta:
        db_table = "accounts_email_verification"
        verbose_name = "Email Verification"
        verbose_name_plural = "Email Verifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["email", "status"]),
            models.Index(fields=["token_hash"]),
        ]

    def __str__(self):
        return f"EmailVerification<{self.email}:{self.status}>"

    @property
    def is_usable(self):
        return self.status == VerificationStatus.PENDING and self.expires_at > timezone.now()

    def mark_verified(self):
        self.status = VerificationStatus.VERIFIED
        self.verified_at = timezone.now()
        self.save(update_fields=["status", "verified_at", "updated_at"])

    def mark_expired(self):
        self.status = VerificationStatus.EXPIRED
        self.save(update_fields=["status", "updated_at"])

    def mark_revoked(self):
        self.status = VerificationStatus.REVOKED
        self.save(update_fields=["status", "updated_at"])

    def increment_attempts(self):
        self.attempts += 1
        self.save(update_fields=["attempts", "updated_at"])