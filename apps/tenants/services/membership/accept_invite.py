from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.constants import InvitationStatus, MembershipStatus, QuotaKey
from apps.tenants.exceptions import InvitationAlreadyAccepted, InvitationExpired, InvitationNotFound, MembershipExists
from apps.tenants.models import TenantInvitation, TenantMembership
from apps.tenants.services.quota import enforce_quota
from apps.tenants.utils import hash_invitation_token


@transaction.atomic
def accept_invite(*, actor, raw_token):
    if actor is None or not raw_token:
        raise BusinessRuleViolation("Actor and raw token are required.")
    token_hash = hash_invitation_token(raw_token)
    invitation = TenantInvitation.objects.select_for_update().filter(token_hash=token_hash).first()
    if invitation is None:
        raise InvitationNotFound()
    if invitation.status == InvitationStatus.ACCEPTED:
        raise InvitationAlreadyAccepted()
    if invitation.status != InvitationStatus.PENDING:
        raise BusinessRuleViolation("Invitation is not pending.", details={"status": invitation.status})
    if invitation.expires_at <= timezone.now():
        invitation.mark_expired()
        record_audit(action=AuditAction.UPDATE, target=invitation, after={"status": invitation.status}, actor=actor, tenant=invitation.tenant, tenant_required=True)
        raise InvitationExpired()
    if (actor.email or "").strip().lower() != invitation.email.lower():
        raise BusinessRuleViolation("This invitation was issued to a different email address.", details={"invited_email": invitation.email})
    existing = TenantMembership.objects.for_user_in_tenant(actor, invitation.tenant).first()
    if existing is not None and existing.status == MembershipStatus.ACTIVE and existing.is_active:
        raise MembershipExists()
    if existing is not None:
        existing.role = invitation.role
        existing.status = MembershipStatus.ACTIVE
        existing.is_active = True
        existing.accepted_at = timezone.now()
        existing.suspended_at = None
        existing.removed_at = None
        existing.updated_by = actor
        existing.save(update_fields=["role", "status", "is_active", "accepted_at", "suspended_at", "removed_at", "updated_by", "updated_at"])
        membership = existing
    else:
        enforce_quota(tenant=invitation.tenant, key=QuotaKey.USERS)
        membership = TenantMembership.objects.create_membership(
            tenant=invitation.tenant,
            user=actor,
            role=invitation.role,
            status=MembershipStatus.ACTIVE,
            is_active=True,
            invited_by=invitation.invited_by,
            invited_at=invitation.created_at,
            accepted_at=timezone.now(),
            created_by=actor,
            updated_by=actor,
        )
    invitation.accept(user=actor, by=actor)
    record_audit(action=AuditAction.CREATE, target=membership, after=membership, actor=actor, tenant=invitation.tenant, tenant_required=True)
    record_audit(action=AuditAction.UPDATE, target=invitation, after={"status": invitation.status}, actor=actor, tenant=invitation.tenant, tenant_required=True)
    return membership