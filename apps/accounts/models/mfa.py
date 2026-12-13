import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.accounts.constants import MFAType
from apps.accounts.managers.mfa import MFADeviceManager
from apps.accounts.validators import validate_totp_secret
from apps.common.models.tenant_scoped import TenantScopedModel


class MFADevice(TenantScopedModel):
    tenant = models.ForeignKey(
        "tenants.Tenant",
        on_delete=models.PROTECT,
        related_name="+",
        db_index=True,
        null=True,
        blank=True,
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mfa_devices")
    mfa_type = models.CharField(max_length=16, choices=MFAType.choices, db_index=True)
    name = models.CharField(max_length=100, blank=True, default="")
    is_primary = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    totp_secret = models.CharField(max_length=64, blank=True, default="", validators=[validate_totp_secret])
    phone_number = models.CharField(max_length=20, blank=True, default="")
    email_address = models.EmailField(blank=True, default="")
    backup_codes = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = MFADeviceManager()
    all_objects = MFADeviceManager()

    class Meta:
        db_table = "accounts_mfa_device"
        verbose_name = "MFA Device"
        verbose_name_plural = "MFA Devices"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "user", "is_active"]),
            models.Index(fields=["tenant", "user", "is_primary"]),
        ]

    def __str__(self):
        return f"{self.user_id}:{self.mfa_type}"

    @property
    def is_confirmed(self):
        return self.confirmed_at is not None

    def confirm(self):
        self.confirmed_at = timezone.now()
        self.is_active = True
        self.save(update_fields=["confirmed_at", "is_active", "updated_at"])

    def deactivate(self):
        self.is_active = False
        self.is_primary = False
        self.save(update_fields=["is_active", "is_primary", "updated_at"])

    def mark_used(self):
        self.last_used_at = timezone.now()
        self.save(update_fields=["last_used_at", "updated_at"])