from django.db import transaction
from django.utils import timezone

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.constants import InvitationStatus
from apps.tenants.exceptions import InvitationNotFound
from apps.tenants.models import TenantInvitation
from apps.tenants.utils import hash_invitation_token


@transaction.atomic
def decline_invite(*, actor, raw_token):
    if actor is None or not raw_token:
        raise BusinessRuleViolation("Actor and raw token are required.")
    invitation = TenantInvitation.objects.select_for_update().filter(token_hash=hash_invitation_token(raw_token)).first()
    if invitation is None:
        raise InvitationNotFound()
    if invitation.status != InvitationStatus.PENDING:
        return invitation
    if invitation.expires_at <= timezone.now():
        invitation.mark_expired()
        record_audit(action=AuditAction.UPDATE, target=invitation, after={"status": invitation.status}, actor=actor, tenant=invitation.tenant, tenant_required=True)
        return invitation
    if (actor.email or "").strip().lower() != invitation.email.lower():
        raise BusinessRuleViolation("This invitation was issued to a different email address.")
    invitation.decline(by=actor)
    record_audit(action=AuditAction.UPDATE, target=invitation, after={"status": invitation.status}, actor=actor, tenant=invitation.tenant, tenant_required=True)
    return invitation