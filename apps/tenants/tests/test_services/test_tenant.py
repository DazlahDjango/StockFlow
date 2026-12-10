import pytest
from django.db import IntegrityError

from apps.common.constants import AuditAction, UserRole
from apps.common.exceptions import BusinessRuleViolation, PermissionDeniedError, TenantContextMissing
from apps.common.models import AuditEvent
from apps.tenants.access.isolation import CrossTenantWriteForbidden
from apps.tenants.constants import MembershipStatus, TenantStatus
from apps.tenants.exceptions import TenantSlugTaken, MembershipNotFound, RoleChangeForbidden
from apps.tenants.models import Tenant, TenantMembership, TenantQuota, TenantSettings
from apps.tenants.services import activate_tenant, archive_tenant, create_tenant, suspend_tenant, transfer_ownership, update_tenant
from apps.tenants.tests.factories import UserFactory


# ─── create_tenant ────────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_create_tenant_bootstraps_all_related_records(owner_user):
    tenant = create_tenant(actor=owner_user, slug="acme-co", name="Acme Co")
    assert tenant.slug == "acme-co"
    assert tenant.name == "Acme Co"
    assert tenant.status == TenantStatus.ACTIVE
    assert tenant.owner_id == owner_user.pk
    assert TenantSettings.objects.for_tenant(tenant).exists()
    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    assert membership is not None
    assert membership.role == UserRole.BUSINESS_OWNER
    assert membership.status == MembershipStatus.ACTIVE
    assert TenantQuota.objects.for_tenant(tenant).count() == 4
    assert AuditEvent.objects.filter(target_type="tenants.tenant", target_id=str(tenant.pk), action=AuditAction.CREATE).exists()


@pytest.mark.django_db
def test_create_tenant_rejects_duplicate_slug(owner_user):
    create_tenant(actor=owner_user, slug="dupe", name="First")
    with pytest.raises(TenantSlugTaken):
        create_tenant(actor=owner_user, slug="dupe", name="Second")


@pytest.mark.django_db
def test_create_tenant_rejects_invalid_slug(owner_user):
    from django.core.exceptions import ValidationError
    with pytest.raises(ValidationError):
        create_tenant(actor=owner_user, slug="INVALID SLUG!", name="Bad")


@pytest.mark.django_db
def test_create_tenant_with_different_owner(owner_user):
    target_owner = UserFactory(email="target@test.local")
    tenant = create_tenant(actor=owner_user, slug="target-owned", name="Target", owner=target_owner)
    assert tenant.owner_id == target_owner.pk
    membership = TenantMembership.objects.resolve_for(target_owner, tenant)
    assert membership is not None
    assert membership.role == UserRole.BUSINESS_OWNER


@pytest.mark.django_db
def test_create_tenant_rolls_back_on_membership_failure(owner_user):
    from django.db import IntegrityError
    from apps.tenants.models import Tenant, TenantMembership

    initial_tenant_count = Tenant.objects.count()
    initial_membership_count = TenantMembership.objects.count()

    # Force a failure inside the atomic block by making the membership insert fail.
    # Simplest: pre-create a tenant with the slug so the DB unique constraint fires.
    # But that would fail at the slug check before any writes.
    #
    # Instead: use raw SQL / direct model creation to construct a scenario where
    # the membership insert fails. The cleanest injection is to break the membership
    # creation by patching the manager method.
    from unittest.mock import patch

    with patch("apps.tenants.managers.membership_manager.MembershipManager.create_membership", side_effect=IntegrityError("simulated")):
        with pytest.raises(IntegrityError):
            create_tenant(actor=owner_user, slug="rollback-test", name="Rollback")

    assert Tenant.objects.count() == initial_tenant_count
    assert TenantMembership.objects.count() == initial_membership_count
    assert TenantSettings.objects.filter(tenant__slug="rollback-test").count() == 0


# ─── suspend_tenant ───────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_suspend_tenant_active(tenant, owner_user):
    result = suspend_tenant(actor=owner_user, tenant=tenant)
    assert result.status == TenantStatus.SUSPENDED
    assert result.suspended_at is not None
    assert AuditEvent.objects.filter(target_type="tenants.tenant", target_id=str(tenant.pk), action=AuditAction.UPDATE).exists()


@pytest.mark.django_db
def test_suspend_tenant_idempotent(tenant, owner_user):
    first = suspend_tenant(actor=owner_user, tenant=tenant)
    first_suspended_at = first.suspended_at
    assert first_suspended_at is not None
    second = suspend_tenant(actor=owner_user, tenant=tenant)
    assert second.status == TenantStatus.SUSPENDED
    assert second.suspended_at == first_suspended_at

@pytest.mark.django_db
def test_suspend_tenant_rejects_archived(tenant, owner_user):
    archive_tenant(actor=owner_user, tenant=tenant)
    with pytest.raises(BusinessRuleViolation):
        suspend_tenant(actor=owner_user, tenant=tenant)


@pytest.mark.django_db
def test_suspend_tenant_requires_admin(tenant, other_user):
    with pytest.raises(PermissionDeniedError):
        suspend_tenant(actor=other_user, tenant=tenant)


@pytest.mark.django_db
def test_suspend_tenant_rejects_cross_tenant(tenant, other_tenant, other_user):
    with pytest.raises((CrossTenantWriteForbidden, PermissionDeniedError)):
        suspend_tenant(actor=other_user, tenant=tenant)


# ─── activate_tenant ──────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_activate_tenant_suspended(tenant, owner_user):
    suspend_tenant(actor=owner_user, tenant=tenant)
    result = activate_tenant(actor=owner_user, tenant=tenant)
    assert result.status == TenantStatus.ACTIVE
    assert result.suspended_at is None


@pytest.mark.django_db
def test_activate_tenant_idempotent(tenant, owner_user):
    result = activate_tenant(actor=owner_user, tenant=tenant)
    assert result.status == TenantStatus.ACTIVE


@pytest.mark.django_db
def test_activate_tenant_rejects_archived(tenant, owner_user):
    archive_tenant(actor=owner_user, tenant=tenant)
    with pytest.raises(BusinessRuleViolation):
        activate_tenant(actor=owner_user, tenant=tenant)


# ─── archive_tenant ───────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_archive_tenant_from_active(tenant, owner_user):
    result = archive_tenant(actor=owner_user, tenant=tenant)
    assert result.status == TenantStatus.ARCHIVED
    assert result.archived_at is not None


@pytest.mark.django_db
def test_archive_tenant_from_suspended(tenant, owner_user):
    suspend_tenant(actor=owner_user, tenant=tenant)
    result = archive_tenant(actor=owner_user, tenant=tenant)
    assert result.status == TenantStatus.ARCHIVED


@pytest.mark.django_db
def test_archive_tenant_idempotent(tenant, owner_user):
    first = archive_tenant(actor=owner_user, tenant=tenant)
    first_archived_at = first.archived_at
    assert first_archived_at is not None
    second = archive_tenant(actor=owner_user, tenant=tenant)
    assert second.archived_at == first_archived_at


# ─── transfer_ownership ───────────────────────────────────────────────────────

@pytest.mark.django_db
def test_transfer_ownership_happy_path(tenant, owner_user):
    new_owner = UserFactory(email="new-owner@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=new_owner, role=UserRole.OPERATIONS_MANAGER, status=MembershipStatus.ACTIVE, is_active=True,
    )
    result = transfer_ownership(actor=owner_user, tenant=tenant, new_owner_membership=membership)
    assert result.owner_id == new_owner.pk
    membership.refresh_from_db()
    assert membership.role == UserRole.BUSINESS_OWNER
    previous_owner_membership = TenantMembership.objects.for_user_in_tenant(owner_user, tenant).first()
    assert previous_owner_membership.role == UserRole.OPERATIONS_MANAGER


@pytest.mark.django_db
def test_transfer_ownership_target_must_be_active(tenant, owner_user):
    new_owner = UserFactory(email="inactive-target@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=new_owner, role=UserRole.OPERATIONS_MANAGER, status=MembershipStatus.SUSPENDED, is_active=False,
    )
    with pytest.raises(RoleChangeForbidden):
        transfer_ownership(actor=owner_user, tenant=tenant, new_owner_membership=membership)


@pytest.mark.django_db
def test_transfer_ownership_idempotent(tenant, owner_user):
    new_owner = UserFactory(email="same-owner@test.local")
    membership = TenantMembership.objects.create_membership(
        tenant=tenant, user=new_owner, role=UserRole.BUSINESS_OWNER, status=MembershipStatus.ACTIVE, is_active=True,
    )
    tenant.owner = new_owner
    tenant.save(update_fields=["owner"])
    result = transfer_ownership(actor=new_owner, tenant=tenant, new_owner_membership=membership)
    assert result.owner_id == new_owner.pk


@pytest.mark.django_db
def test_transfer_ownership_cross_tenant_rejected(tenant, other_tenant, owner_user, other_user):
    foreign_membership = TenantMembership.objects.resolve_for(other_user, other_tenant)
    with pytest.raises((MembershipNotFound, CrossTenantWriteForbidden, PermissionDeniedError)):
        transfer_ownership(actor=owner_user, tenant=tenant, new_owner_membership=foreign_membership)




# ─── update_tenant ────────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_update_tenant_happy_path(tenant, owner_user):
    result = update_tenant(actor=owner_user, tenant=tenant, name="Renamed Co", currency="USD")
    assert result.name == "Renamed Co"
    assert result.currency == "USD"


@pytest.mark.django_db
def test_update_tenant_rejects_unknown_field(tenant, owner_user):
    with pytest.raises(BusinessRuleViolation):
        update_tenant(actor=owner_user, tenant=tenant, slug="new-slug")


@pytest.mark.django_db
def test_update_tenant_noop_returns_without_audit(tenant, owner_user):
    initial_audit_count = AuditEvent.objects.filter(target_type="tenants.tenant", action=AuditAction.UPDATE).count()
    update_tenant(actor=owner_user, tenant=tenant, name=tenant.name)
    assert AuditEvent.objects.filter(target_type="tenants.tenant", action=AuditAction.UPDATE).count() == initial_audit_count


@pytest.mark.django_db
def test_update_tenant_requires_admin(tenant, other_user):
    with pytest.raises(PermissionDeniedError):
        update_tenant(actor=other_user, tenant=tenant, name="Nope")