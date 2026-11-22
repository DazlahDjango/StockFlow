from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.common.constants import UserRole
from apps.common.models import TimeStampedModel
from apps.tenants.constants import (
    INVITATION_EMAIL_MAX_LENGTH,
    INVITATION_TTL_HOURS,
    INVITATION_TOKEN_LENGTH,
    InvitationStatus,
)
from apps.tenants.managers import InvitationManager
from apps.tenants.validators import validate_role


class TenantInvitation(TimeStampedModel):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, related_name="invitations", db_index=True)
    email = models.EmailField(_("email"), max_length=INVITATION_EMAIL_MAX_LENGTH, db_index=True)
    role = models.CharField(_("role"), max_length=32, choices=UserRole.choices, db_index=True, validators=[validate_role])
    token_hash = models.CharField(max_length=INVITATION_TOKEN_LENGTH, unique=True, db_index=True)
    status = models.CharField(_("status"), max_length=16, choices=InvitationStatus.choices, default=InvitationStatus.PENDING, db_index=True)
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="sent_tenant_invitations")
    accepted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="accepted_tenant_invitations")
    accepted_at = models.DateTimeField(null=True, blank=True)
    declined_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    expired_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(db_index=True)

    objects = InvitationManager()

    class Meta:
        verbose_name = _("tenant invitation")
        verbose_name_plural = _("tenant invitations")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["email", "status"]),
            models.Index(fields=["status", "expires_at"]),
        ]

    def __str__(self):
        return f"{self.email}@{self.tenant_id}:{self.status}"

    @property
    def is_expired(self):
        return self.status == InvitationStatus.PENDING and self.expires_at <= timezone.now()

    def accept(self, *, user, by=None):
        self.status = InvitationStatus.ACCEPTED
        self.accepted_at = timezone.now()
        self.accepted_by = user
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "accepted_at", "accepted_by", "updated_by", "updated_at"])

    def decline(self, *, by=None):
        self.status = InvitationStatus.DECLINED
        self.declined_at = timezone.now()
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "declined_at", "updated_by", "updated_at"])

    def revoke(self, *, by=None):
        self.status = InvitationStatus.REVOKED
        self.revoked_at = timezone.now()
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "revoked_at", "updated_by", "updated_at"])

    def mark_expired(self):
        self.status = InvitationStatus.EXPIRED
        self.expired_at = timezone.now()
        self.save(update_fields=["status", "expired_at", "updated_at"])

    def save(self, *args, **kwargs):
        if not self.expires_at and self.created_at:
            self.expires_at = self.created_at + timezone.timedelta(hours=INVITATION_TTL_HOURS)
        super().save(*args, **kwargs)