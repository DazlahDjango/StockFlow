from django.db import models
from django.utils import timezone

from apps.tenants.constants import INVITATION_TTL_HOURS, InvitationStatus


class InvitationQuerySet(models.QuerySet):
    def pending(self):
        return self.filter(status=InvitationStatus.PENDING)

    def accepted(self):
        return self.filter(status=InvitationStatus.ACCEPTED)

    def declined(self):
        return self.filter(status=InvitationStatus.DECLINED)

    def revoked(self):
        return self.filter(status=InvitationStatus.REVOKED)

    def expired(self):
        return self.filter(status=InvitationStatus.EXPIRED)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def for_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=email.strip())

    def for_token_hash(self, token_hash):
        if not token_hash:
            return self.none()
        return self.filter(token_hash=token_hash)

    def pending_for_email_in_tenant(self, email, tenant):
        return self.for_tenant(tenant).for_email(email).pending()

    def expired_by_time(self, *, now=None, ttl_hours=INVITATION_TTL_HOURS):
        reference = now or timezone.now()
        cutoff = reference - timezone.timedelta(hours=ttl_hours)
        return self.pending().filter(created_at__lt=cutoff)

    def due_for_expiry_marking(self):
        return self.expired_by_time()

    def with_tenant(self):
        return self.select_related("tenant")

    def with_invited_by(self):
        return self.select_related("invited_by")

    def all_invitations(self):
        return self