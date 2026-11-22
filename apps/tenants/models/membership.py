from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.common.constants import UserRole
from apps.common.models import SoftDeleteModel, TimeStampedModel
from apps.tenants.constants import MEMBERSHIP_ROLE_MAX_LENGTH, MEMBERSHIP_STATUS_MAX_LENGTH, MembershipStatus
from apps.tenants.managers import MembershipManager
from apps.tenants.validators import validate_role


class TenantMembership(TimeStampedModel, SoftDeleteModel):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, related_name="memberships", db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships", db_index=True)
    role = models.CharField(_("role"), max_length=MEMBERSHIP_ROLE_MAX_LENGTH, choices=UserRole.choices, db_index=True, validators=[validate_role])
    status = models.CharField(_("status"), max_length=MEMBERSHIP_STATUS_MAX_LENGTH, choices=MembershipStatus.choices, default=MembershipStatus.INVITED, db_index=True)
    is_active = models.BooleanField(_("active"), default=True, db_index=True)
    invited_at = models.DateTimeField(null=True, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    suspended_at = models.DateTimeField(null=True, blank=True)
    removed_at = models.DateTimeField(null=True, blank=True)
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="sent_membership_invites")

    objects = MembershipManager()

    class Meta:
        verbose_name = _("tenant membership")
        verbose_name_plural = _("tenant memberships")
        ordering = ["tenant_id", "user_id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "user"], name="tenants_membership_tenant_user_unique"),
            models.CheckConstraint(condition=models.Q(is_active=False) | models.Q(status="active"), name="tenants_membership_active_implies_status"),
        ]
        indexes = [
            models.Index(fields=["tenant", "status", "is_active"]),
            models.Index(fields=["user", "status", "is_active"]),
            models.Index(fields=["tenant", "role"]),
            models.Index(fields=["is_deleted", "tenant", "is_active"]),
        ]

    def __str__(self):
        return f"{self.user_id}@{self.tenant_id}:{self.role}"

    def accept(self, *, by=None):
        self.status = MembershipStatus.ACTIVE
        self.is_active = True
        self.accepted_at = timezone.now()
        self.suspended_at = None
        self.removed_at = None
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "is_active", "accepted_at", "suspended_at", "removed_at", "updated_by", "updated_at"])

    def suspend(self, *, by=None):
        self.status = MembershipStatus.SUSPENDED
        self.is_active = False
        self.suspended_at = timezone.now()
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "is_active", "suspended_at", "updated_by", "updated_at"])

    def reactivate(self, *, by=None):
        self.status = MembershipStatus.ACTIVE
        self.is_active = True
        self.suspended_at = None
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "is_active", "suspended_at", "updated_by", "updated_at"])

    def remove(self, *, by=None):
        self.status = MembershipStatus.REMOVED
        self.is_active = False
        self.removed_at = timezone.now()
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "is_active", "removed_at", "updated_by", "updated_at"])