import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.accounts.constants import APIKeyStatus
from apps.accounts.managers.api_key import APIKeyManager
from apps.common.models.tenant_scoped import TenantScopedModel


class APIKey(TenantScopedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="api_keys")
    name = models.CharField(max_length=100)
    prefix = models.CharField(max_length=16, db_index=True)
    key_hash = models.CharField(max_length=128, unique=True, db_index=True)
    status = models.CharField(max_length=16, choices=APIKeyStatus.choices, default=APIKeyStatus.ACTIVE, db_index=True)
    scopes = models.JSONField(default=list, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    last_used_ip = models.GenericIPAddressField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = APIKeyManager()
    all_objects = APIKeyManager()

    class Meta:
        db_table = "accounts_api_key"
        verbose_name = "API Key"
        verbose_name_plural = "API Keys"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "user", "status"]),
            models.Index(fields=["tenant", "prefix"]),
            models.Index(fields=["key_hash"]),
        ]

    def __str__(self):
        return f"{self.prefix}…{self.name}"

    @property
    def is_usable(self):
        if self.status != APIKeyStatus.ACTIVE or self.is_deleted:
            return False
        if self.expires_at is not None and self.expires_at <= timezone.now():
            return False
        return True

    def revoke(self):
        self.status = APIKeyStatus.REVOKED
        self.revoked_at = timezone.now()
        self.save(update_fields=["status", "revoked_at", "updated_at"])

    def mark_used(self, ip=None):
        self.last_used_at = timezone.now()
        self.last_used_ip = ip
        self.save(update_fields=["last_used_at", "last_used_ip", "updated_at"])