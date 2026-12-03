import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.accounts.constants import SessionRevokeReason, SessionStatus
from apps.accounts.managers.session import SessionManager
from apps.common.models.tenant_scoped import TenantScopedModel


class Session(TenantScopedModel):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.PROTECT, related_name="+", db_index=True, null=True, blank=True)
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sessions")
    token_jti = models.CharField(max_length=64, unique=True, db_index=True)
    refresh_jti = models.CharField(max_length=64, blank=True, default="", db_index=True)
    status = models.CharField(max_length=16, choices=SessionStatus.choices, default=SessionStatus.ACTIVE, db_index=True)
    revoke_reason = models.CharField(max_length=32, choices=SessionRevokeReason.choices, blank=True, default="")
    device_id = models.CharField(max_length=128, blank=True, default="", db_index=True)
    device_name = models.CharField(max_length=150, blank=True, default="")
    device_type = models.CharField(max_length=32, blank=True, default="")
    user_agent = models.CharField(max_length=500, blank=True, default="")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    location = models.CharField(max_length=150, blank=True, default="")
    issued_at = models.DateTimeField(default=timezone.now, db_index=True)
    last_activity_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(db_index=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    logged_out_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = SessionManager()
    all_objects = SessionManager()

    class Meta:
        db_table = "accounts_session"
        verbose_name = "Session"
        verbose_name_plural = "Sessions"
        ordering = ["-issued_at"]
        indexes = [
            models.Index(fields=["tenant", "user", "status"]),
            models.Index(fields=["tenant", "token_jti"]),
            models.Index(fields=["tenant", "expires_at"]),
            models.Index(fields=["user", "status"]),
        ]

    def __str__(self):
        return f"{self.user_id}:{self.token_jti}"

    @property
    def is_active(self):
        return self.status == SessionStatus.ACTIVE and self.expires_at > timezone.now()

    @property
    def is_expired(self):
        return self.expires_at <= timezone.now()

    def revoke(self, reason=SessionRevokeReason.USER_REVOKED):
        self.status = SessionStatus.REVOKED
        self.revoke_reason = reason
        self.revoked_at = timezone.now()
        self.save(update_fields=["status", "revoke_reason", "revoked_at", "updated_at"])

    def logout(self):
        self.status = SessionStatus.LOGGED_OUT
        self.revoke_reason = SessionRevokeReason.USER_LOGOUT
        self.logged_out_at = timezone.now()
        self.save(update_fields=["status", "revoke_reason", "logged_out_at", "updated_at"])

    def touch_activity(self):
        self.last_activity_at = timezone.now()
        self.save(update_fields=["last_activity_at", "updated_at"])