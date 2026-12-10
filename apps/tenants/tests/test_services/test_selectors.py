import pytest

from apps.tenants.constants import InvitationStatus, MembershipStatus
from apps.tenants.models import TenantMembership
from apps.tenants.services import invite_member
from apps.tenants.services.selectors import (
    analytics_for_tenant,
    list_active_members,
    list_all_members,
    list_tenants_for_user,
    tenant_detail,
    tenant_summary,
)
from apps.tenants.services.selectors.membership_selectors import list_pending_invitations
from apps.tenants.tests.factories import UserFactory


@pytest.mark.django_db
def test_list_tenants_for_user_only_returns_memberships(tenant, other_tenant, owner_user, other_user):
    tenants = list(list_tenants_for_user(owner_user))
    assert tenant in tenants
    assert other_tenant not in tenants


@pytest.mark.django_db
def test_list_tenants_for_user_empty_for_anonymous():
    assert list_tenants_for_user(None).count() == 0


@pytest.mark.django_db
def test_tenant_detail_returns_annotated(tenant, owner_user):
    result = tenant_detail(tenant)
    assert result.pk == tenant.pk
    assert hasattr(result, "member_count")


@pytest.mark.django_db
def test_tenant_summary_aggregates(tenant, owner_user):
    target = UserFactory(email="summary@test.local")
    TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role="sales_representative", status=MembershipStatus.ACTIVE, is_active=True,
    )
    summary = tenant_summary(tenant)
    assert summary["id"] == tenant.pk
    assert summary["slug"] == tenant.slug
    assert summary["member_count"] >= 1


@pytest.mark.django_db
def test_list_active_members(tenant, owner_user):
    target = UserFactory(email="active-member@test.local")
    TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role="sales_representative", status=MembershipStatus.ACTIVE, is_active=True,
    )
    active = list(list_active_members(tenant))
    assert any(m.user_id == target.pk for m in active)


@pytest.mark.django_db
def test_list_all_members_includes_suspended(tenant, owner_user):
    target = UserFactory(email="suspended-member@test.local")
    TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role="sales_representative", status=MembershipStatus.SUSPENDED, is_active=False,
    )
    all_members = list(list_all_members(tenant))
    assert any(m.user_id == target.pk for m in all_members)


@pytest.mark.django_db
def test_list_pending_invitations(tenant, owner_user):
    invite_member(actor=owner_user, tenant=tenant, email="pending@test.local", role="sales_representative")
    pending = list(list_pending_invitations(tenant))
    assert len(pending) >= 1
    assert all(i.status == InvitationStatus.PENDING for i in pending)


@pytest.mark.django_db
def test_analytics_for_tenant(tenant, owner_user):
    target = UserFactory(email="analytics@test.local")
    TenantMembership.objects.create_membership(
        tenant=tenant, user=target, role="sales_representative", status=MembershipStatus.ACTIVE, is_active=True,
    )
    analytics = analytics_for_tenant(tenant)
    assert "members_by_role" in analytics
    assert "members_by_status" in analytics
    assert "invitations_by_status" in analytics
    assert analytics["active_members"] >= 1