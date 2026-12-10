from datetime import timedelta

import pytest
from django.utils import timezone

from apps.common.constants import AuditAction, UserRole
from apps.common.exceptions import BusinessRuleViolation, PermissionDeniedError
from apps.common.models import AuditEvent
from apps.tenants.constants import INVITATION_RESEND_COOLDOWN_MINUTES, InvitationStatus, MembershipStatus, QuotaKey
from apps.tenants.exceptions import (
    InvitationAlreadyAccepted,
    InvitationCooldown,
    InvitationExpired,
    InvitationNotFound,
    LastOwnerRemovalForbidden,
    MembershipExists,
    MembershipNotFound,
    RoleChangeForbidden,
)
from apps.tenants.models import TenantInvitation, TenantMembership, TenantQuota
from apps.tenants.services import (
    accept_invite,
    change_role,
    decline_invite,
    invite_member,
    reactivate_member,
    remove_member,
    revoke_invite,
    suspend_member,
)
from apps.tenants.tests.factories import UserFactory


# ─── invite_member ────────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_invite_member_happy_path(tenant, owner_user):
    invitation, raw_token = invite_member(actor=owner_user, tenant=tenant, email="new@test.local", role=UserRole.SALES_REPRESENTATIVE)
    assert invitation.status == InvitationStatus.PENDING
    assert invitation.email == "new@test.local"
    assert invitation.role == UserRole.SALES_REPRESENTATIVE
    assert raw_token
    assert invitation.token_hash != raw_token
    assert AuditEvent.objects.filter(target_type="tenants.tenantinvitation", action=AuditAction.CREATE).exists()


@pytest.mark.django_db
def test_invite_member_normalizes_email(tenant, owner_user):
    invitation, _ = invite_member(actor=owner_user, tenant=tenant, email="  Foo@Example.COM  ", role=UserRole.SALES_REPRESENTATIVE)
    assert invitation.email == "foo@example.com"


@pytest.mark.django_db
def test_invite_member_requires_admin(tenant, other_user):
    with pytest.raises(PermissionDeniedError):
        invite_member(actor=other_user, tenant=tenant, email="blocked@test.local", role=UserRole.SALES_REPRESENTATIVE)


@pytest.mark.django_db
def test_invite_member_owner_invite_owner_requires_owner(tenant, owner_user):
    from apps.tenants.models import TenantMembership
    from apps.tenants.constants import MembershipStatus as MS
    admin_user = UserFactory(email="admin@test.local")
    TenantMembership.objects.create_membership(
        tenant=tenant, user=admin_user, role=UserRole.SYSTEM_ADMIN, status=MS.ACTIVE, is_active=True,
    )
    with pytest.raises(RoleChangeForbidden):
        invite_member(actor=admin_user, tenant=tenant, email="owner-target@test.local", role=UserRole.BUSINESS_OWNER)


@pytest.mark.django_db
def test_invite_member_rejects_existing_member(tenant, owner_user):
    with pytest.raises(MembershipExists):
        invite_member(actor=owner_user, tenant=tenant, email=owner_user.email, role=UserRole.SALES_REPRESENTATIVE)


@pytest.mark.django_db
def test_invite_member_cooldown_enforced(tenant, owner_user):
    invite_member(actor=owner_user, tenant=tenant, email="cooldown@test.local", role=UserRole.SALES_REPRESENTATIVE)
    with pytest.raises(InvitationCooldown):
        invite_member(actor=owner_user, tenant=tenant, email="cooldown@test.local", role=UserRole.SALES_REPRESENTATIVE)


@pytest.mark.django_db
def test_invite_member_consumes_quota(tenant, owner_user):
    quota_before = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS).used
    invite_member(actor=owner_user, tenant=tenant, email="quota@test.local", role=UserRole.SALES_REPRESENTATIVE)
    quota_after = TenantQuota.objects.for_tenant_key(tenant, QuotaKey.USERS).used
    assert quota_after == quota_before + 1


@pytest.mark.django_db
def test_invite_member_rejects_unknown_role(tenant, owner_user):
    with pytest.raises(BusinessRuleViolation):
        invite_member(actor=owner_user, tenant=tenant, email="role@test.local", role="super_king")


# ─── accept_invite ────────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_accept_invite_happy_path(tenant, owner_user):
    invitee = UserFactory(email="invitee@test.local")
    invitation, raw_token = invite_member(actor=owner_user, tenant=tenant, email=invitee.email, role=UserRole.SALES_REPRESENTATIVE)
    membership = accept_invite(actor=invitee, raw_token=raw_token)
    assert membership.tenant_id == tenant.pk
    assert membership.user_id == invitee.pk
    assert membership.role == UserRole.SALES_REPRESENTATIVE
    assert membership.status == MembershipStatus.ACTIVE
    invitation.refresh_from_db()
    assert invitation.status == InvitationStatus.ACCEPTED


@pytest.mark.django_db
def test_accept_invite_email_must_match(tenant, owner_user):
    invitee = UserFactory(email="wrong-email@test.local")
    invitation, raw_token = invite_member(actor=owner_user, tenant=tenant, email="intended@test.local", role=UserRole.SALES_REPRESENTATIVE)
    with pytest.raises(BusinessRuleViolation):
        accept_invite(actor=invitee, raw_token=raw_token)


@pytest.mark.django_db
def test_accept_invite_expired(tenant, owner_user):
    invitee = UserFactory(email="expired@test.local")
    invitation, raw_token = invite_member(actor=owner_user, tenant=tenant, email=invitee.email, role=UserRole.SALES_REPRESENTATIVE)
    invitation.expires_at = timezone.now() - timedelta(hours=1)
    invitation.save(update_fields=["expires_at"])
    with pytest.raises(InvitationExpired):
        accept_invite(actor=invitee, raw_token=raw_token)


@pytest.mark.django_db
def test_accept_invite_already_accepted(tenant, owner_user):
    invitee = UserFactory(email="dup-accept@test.local")
    invitation, raw_token = invite_member(actor=owner_user, tenant=tenant, email=invitee.email, role=UserRole.SALES_REPRESENTATIVE)
    accept_invite(actor=invitee, raw_token=raw_token)
    with pytest.raises(InvitationAlreadyAccepted):
        accept_invite(actor=invitee, raw_token=raw_token)


@pytest.mark.django_db
def test_accept_invite_invalid_token(tenant):
    invitee = UserFactory(email="invalid@test.local")
    with pytest.raises(InvitationNotFound):
        accept_invite(actor=invitee, raw_token="this-token-does-not-exist")


@pytest.mark.django_db
def test_accept_invite_reactivates_removed_membership(tenant, owner_user):
    invitee = UserFactory(email="reactivate@test.local")
    invitation, raw_token = invite_member(actor=owner_user, tenant=tenant, email=invitee.email, role=UserRole.SALES_REPRESENTATIVE)
    membership = accept_invite(actor=invitee, raw_token=raw_token)
    remove_member(actor=owner_user, tenant=tenant, membership=membership)
    invitation2, raw_token2 = invite_member(actor=owner_user, tenant=tenant, email=invitee.email, role=UserRole.WAREHOUSE_MANAGER, raw_token="x" * 64)
    reactivated = accept_invite(actor=invitee, raw_token=raw_token2)
    assert reactivated.pk == membership.pk
    assert reactivated.role == UserRole.WAREHOUSE_MANAGER
    assert reactivated.status == MembershipStatus.ACTIVE


# ─── decline_invite ───────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_decline_invite_happy_path(tenant, owner_user):
    invitee = UserFactory(email="decline@test.local")
    invitation, raw_token = invite_member(actor=owner_user, tenant=tenant, email=invitee.email, role=UserRole.SALES_REPRESENTATIVE)
    result = decline_invite(actor=invitee, raw_token=raw_token)
    assert result.status == InvitationStatus.DECLINED


@pytest.mark.django_db
def test_decline_invite_idempotent(tenant, owner_user):
    invitee = UserFactory(email="decline-idem@test.local")
    invitation, raw_token = invite_member(actor=owner_user, tenant=tenant, email=invitee.email, role=UserRole.SALES_REPRESENTATIVE)
    decline_invite(actor=invitee, raw_token=raw_token)
    result = decline_invite(actor=invitee, raw_token=raw_token)
    assert result.status == InvitationStatus.DECLINED


# ─── revoke_invite ────────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_revoke_invite_happy_path(tenant, owner_user):
    invitation, _ = invite_member(actor=owner_user, tenant=tenant, email="revoke@test.local", role=UserRole.SALES_REPRESENTATIVE)
    result = revoke_invite(actor=owner_user, tenant=tenant, invitation=invitation)
    assert result.status == InvitationStatus.REVOKED


@pytest.mark.django_db
def test_revoke_invite_requires_admin(tenant, owner_user, other_user):
    invitation, _ = invite_member(actor=owner_user, tenant=tenant, email="revoke-admin@test.local", role=UserRole.SALES_REPRESENTATIVE)
    with pytest.raises(PermissionDeniedError):
        revoke_invite(actor=other_user, tenant=tenant, invitation=invitation)


def owner_user_fixture(tenant):
    return tenant.owner


# ─── change_role ──────────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_change_role_happy_path(tenant, owner_user):
    target = UserFactory(email="role-target@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role=UserRole.SALES_REPRESENTATIVE, status=MembershipStatus.ACTIVE, is_active=True,
    )
    result = change_role(actor=owner_user, tenant=tenant, membership=membership, new_role=UserRole.OPERATIONS_MANAGER)
    assert result.role == UserRole.OPERATIONS_MANAGER


@pytest.mark.django_db
def test_change_role_last_owner_cannot_be_demoted(tenant, owner_user):
    owner_membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    with pytest.raises(LastOwnerRemovalForbidden):
        change_role(actor=owner_user, tenant=tenant, membership=owner_membership, new_role=UserRole.OPERATIONS_MANAGER)


@pytest.mark.django_db
def test_change_role_idempotent(tenant, owner_user):
    target = UserFactory(email="role-idem@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role=UserRole.SALES_REPRESENTATIVE, status=MembershipStatus.ACTIVE, is_active=True,
    )
    change_role(actor=owner_user, tenant=tenant, membership=membership, new_role=UserRole.OPERATIONS_MANAGER)
    result = change_role(actor=owner_user, tenant=tenant, membership=membership, new_role=UserRole.OPERATIONS_MANAGER)
    assert result.role == UserRole.OPERATIONS_MANAGER


# ─── suspend / reactivate / remove ────────────────────────────────────────────

@pytest.mark.django_db
def test_suspend_member_happy_path(tenant, owner_user):
    target = UserFactory(email="suspend-target@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role=UserRole.SALES_REPRESENTATIVE, status=MembershipStatus.ACTIVE, is_active=True,
    )
    result = suspend_member(actor=owner_user, tenant=tenant, membership=membership)
    assert result.status == MembershipStatus.SUSPENDED
    assert result.is_active is False


@pytest.mark.django_db
def test_suspend_member_last_owner_guard(tenant, owner_user):
    owner_membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    with pytest.raises(LastOwnerRemovalForbidden):
        suspend_member(actor=owner_user, tenant=tenant, membership=owner_membership)


@pytest.mark.django_db
def test_reactivate_member_happy_path(tenant, owner_user):
    target = UserFactory(email="react-target@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role=UserRole.SALES_REPRESENTATIVE, status=MembershipStatus.SUSPENDED, is_active=False,
    )
    result = reactivate_member(actor=owner_user, tenant=tenant, membership=membership)
    assert result.status == MembershipStatus.ACTIVE
    assert result.is_active is True


@pytest.mark.django_db
def test_reactivate_removed_member_rejected(tenant, owner_user):
    target = UserFactory(email="removed-react@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role=UserRole.SALES_REPRESENTATIVE, status=MembershipStatus.REMOVED, is_active=False,
    )
    with pytest.raises(BusinessRuleViolation):
        reactivate_member(actor=owner_user, tenant=tenant, membership=membership)


@pytest.mark.django_db
def test_remove_member_happy_path(tenant, owner_user):
    target = UserFactory(email="remove-target@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role=UserRole.SALES_REPRESENTATIVE, status=MembershipStatus.ACTIVE, is_active=True,
    )
    result = remove_member(actor=owner_user, tenant=tenant, membership=membership)
    assert result.status == MembershipStatus.REMOVED
    assert result.is_active is False


@pytest.mark.django_db
def test_remove_member_last_owner_guard(tenant, owner_user):
    owner_membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    with pytest.raises(LastOwnerRemovalForbidden):
        remove_member(actor=owner_user, tenant=tenant, membership=owner_membership)