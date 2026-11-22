from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.common.constants import AuditAction, UserRole
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin
from apps.tenants.constants import INVITATION_RESEND_COOLDOWN_MINUTES, INVITATION_TTL_HOURS, InvitationStatus, QuotaKey
from apps.tenants.exceptions import InvitationCooldown, MembershipExists, RoleChangeForbidden
from apps.tenants.models import TenantInvitation
from apps.tenants.services.quota import enforce_quota
from apps.tenants.utils import generate_invitation_token, hash_invitation_token


@transaction.atomic
def invite_member(*, actor, tenant, email, role, raw_token=None):
    if tenant is None or not email:
        raise BusinessRuleViolation("Tenant and email are required.")
    if role not in UserRole.values:
        raise BusinessRuleViolation("Unknown role.", details={"role": role})
    assert_tenant_admin(actor, tenant)
    if role == UserRole.BUSINESS_OWNER and actor_role(actor, tenant) != UserRole.BUSINESS_OWNER:
        raise RoleChangeForbidden("Only a business owner can invite another business owner.")
    normalized_email = email.strip().lower()
    if _is_existing_member(tenant, normalized_email):
        raise MembershipExists(details={"email": normalized_email})
    _guard_resend_cooldown(tenant, normalized_email)
    enforce_quota(tenant=tenant, key=QuotaKey.USERS)
    token = raw_token or generate_invitation_token()
    invitation = TenantInvitation.objects.create(
        tenant=tenant,
        email=normalized_email,
        role=role,
        token_hash=hash_invitation_token(token),
        status=InvitationStatus.PENDING,
        invited_by=actor,
        expires_at=timezone.now() + timedelta(hours=INVITATION_TTL_HOURS),
        created_by=actor,
        updated_by=actor,
    )
    record_audit(action=AuditAction.CREATE, target=invitation, after=invitation, actor=actor, tenant=tenant, tenant_required=True)
    return invitation, token


def actor_role(actor, tenant):
    from apps.tenants.models import TenantMembership
    membership = TenantMembership.objects.resolve_for(actor, tenant)
    return membership.role if membership is not None else None


def _is_existing_member(tenant, email):
    from apps.tenants.models import TenantMembership
    return TenantMembership.objects.for_tenant(tenant).active().filter(user__email__iexact=email).exists()


def _guard_resend_cooldown(tenant, email):
    recent = TenantInvitation.objects.for_tenant(tenant).for_email(email).pending().filter(created_at__gte=timezone.now() - timedelta(minutes=INVITATION_RESEND_COOLDOWN_MINUTES)).first()
    if recent is not None:
        raise InvitationCooldown(details={"email": email, "wait_minutes": INVITATION_RESEND_COOLDOWN_MINUTES})