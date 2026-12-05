import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.common.constants import UserRole
from apps.tenants.constants import DomainStatus, InvitationStatus, MembershipStatus, TenantStatus
from apps.tenants.models import TenantDomain, TenantInvitation, TenantMembership
from apps.tenants.services import add_domain, create_tenant, invite_member
from apps.tenants.tests.factories import UserFactory


# ═══════════════════════════════════════════════════════════════════════════════
# FIXTURES — two tenants, no cross-membership
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def user_a(db):
    return User.objects.create_user(email="alice@tenant-a.local", username="alice_tenant_a", password="test-pass-123")


@pytest.fixture
def user_b(db):
    return User.objects.create_user(email="bob@tenant-b.local", username="bob_tenant_b", password="test-pass-123")


@pytest.fixture
def tenant_a(user_a):
    return create_tenant(actor=user_a, slug="tenant-a", name="Tenant A")


@pytest.fixture
def tenant_b(user_b):
    return create_tenant(actor=user_b, slug="tenant-b", name="Tenant B")


def _client_for(user, tenant=None):
    client = APIClient()
    if tenant is None:
        client.force_authenticate(user=user)
        return client

    from apps.accounts.constants import UserStatus
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService

    user.status = UserStatus.ACTIVE
    user.is_active = True
    user.is_email_verified = True
    user.save(update_fields=["status", "is_active", "is_email_verified"])
    session = SessionService.create_session(user=user, tenant=tenant)
    tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client


@pytest.fixture
def client_a(user_a, tenant_a):
    return _client_for(user_a, tenant_a)


@pytest.fixture
def client_b(user_b, tenant_b):
    return _client_for(user_b, tenant_b)


@pytest.fixture
def anon_client():
    return APIClient()


@pytest.fixture
def membership_in_tenant_b(tenant_b):
    extra_user = UserFactory(email="extra-in-b@tenant-b.local")
    return TenantMembership.objects.create_membership(
        tenant=tenant_b,
        user=extra_user,
        role=UserRole.SALES_REPRESENTATIVE,
        status=MembershipStatus.ACTIVE,
        is_active=True,
    )


@pytest.fixture
def domain_in_tenant_b(tenant_b, user_b):
    return add_domain(actor=user_b, tenant=tenant_b, hostname="b-only.example.com")


@pytest.fixture
def invitation_in_tenant_b(tenant_b, user_b):
    invitation, _ = invite_member(
        actor=user_b,
        tenant=tenant_b,
        email="b-invite@tenant-b.local",
        role=UserRole.SALES_REPRESENTATIVE,
        raw_token="a" * 64,
    )
    return invitation


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 1 — Middleware gate
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_middleware_allows_own_tenant_access(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/")
    assert response.status_code == 200
    assert response.json()["data"]["slug"] == tenant_a.slug


@pytest.mark.django_db
def test_middleware_rejects_other_tenant_access(user_a, tenant_b):
    response = _client_for(user_a, tenant_b).get(f"/api/tenants/t/{tenant_b.slug}/")
    assert response.status_code == 403
    body = response.json()
    assert body["error"]["code"] == "tenant_membership_required"
    assert body["error"]["status"] == 403


@pytest.mark.django_db
def test_middleware_rejects_nonexistent_tenant(client_a):
    response = client_a.get("/api/tenants/t/does-not-exist/")
    assert response.status_code == 403
    body = response.json()
    assert body["error"]["code"] == "tenant_not_found"
    assert body["error"]["status"] == 403


@pytest.mark.django_db
def test_middleware_rejects_anonymous_on_tenant_path(anon_client, tenant_a):
    response = anon_client.get(f"/api/tenants/t/{tenant_a.slug}/")
    assert response.status_code in (401, 403)
    assert "error" in response.json()


@pytest.mark.django_db
def test_middleware_rejects_suspended_tenant_access(client_a, user_a):
    tenant = create_tenant(actor=user_a, slug="suspended-tenant", name="Suspended")
    tenant.suspend(by=user_a)
    response = client_a.get(f"/api/tenants/t/{tenant.slug}/")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "tenant_not_found"


@pytest.mark.django_db
def test_middleware_rejects_archived_tenant_access(client_a, user_a):
    tenant = create_tenant(actor=user_a, slug="archived-tenant", name="Archived")
    tenant.archive(by=user_a)
    response = client_a.get(f"/api/tenants/t/{tenant.slug}/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_middleware_rejects_removed_membership(client_a, user_a, tenant_a):
    membership = TenantMembership.objects.resolve_for(user_a, tenant_a)
    membership.remove(by=user_a)
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "tenant_membership_required"


@pytest.mark.django_db
def test_middleware_rejects_suspended_membership(client_a, user_a, tenant_a):
    membership = TenantMembership.objects.resolve_for(user_a, tenant_a)
    membership.suspend(by=user_a)
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_middleware_bypasses_non_tenant_paths(user_a):
    response = _client_for(user_a).get("/api/tenants/tenants/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_middleware_bypasses_invitation_accept_path(anon_client):
    response = anon_client.post(
        "/api/tenants/invitations/accept/",
        {"token": "invalid-token-here-12345"},
        format="json",
    )
    assert response.status_code in (401, 403, 404)


@pytest.mark.django_db
def test_middleware_sets_tenant_context(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/context/")
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["tenant"]["slug"] == tenant_a.slug
    assert body["data"]["membership"]["role"] == UserRole.BUSINESS_OWNER


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 2 — Read isolation
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_member_list_only_returns_own_tenant_members(client_a, tenant_a, tenant_b, membership_in_tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/")
    assert response.status_code == 200
    returned_ids = [m["id"] for m in response.json()["data"]]
    assert membership_in_tenant_b.pk not in returned_ids


@pytest.mark.django_db
def test_member_detail_cross_tenant_returns_404(client_a, tenant_a, membership_in_tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/{membership_in_tenant_b.pk}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_domain_list_only_returns_own_tenant_domains(client_a, tenant_a, tenant_b, domain_in_tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/domains/")
    assert response.status_code == 200
    returned_hostnames = [d["hostname"] for d in response.json()["data"]]
    assert domain_in_tenant_b.hostname not in returned_hostnames


@pytest.mark.django_db
def test_invitation_list_only_returns_own_tenant_invitations(client_a, tenant_a, tenant_b, invitation_in_tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/invitations/")
    assert response.status_code == 200
    returned_emails = [i["email"] for i in response.json()["data"]]
    assert invitation_in_tenant_b.email not in returned_emails


@pytest.mark.django_db
def test_settings_read_returns_own_tenant_settings(client_a, tenant_a, tenant_b):
    from apps.tenants.services import update_settings
    update_settings(actor=tenant_b.owner, tenant=tenant_b, currency="USD")
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/settings/")
    assert response.status_code == 200
    assert response.json()["data"]["currency"] == tenant_a.currency


@pytest.mark.django_db
def test_tenant_list_only_returns_own_memberships(user_a, tenant_a, tenant_b):
    response = _client_for(user_a).get("/api/tenants/tenants/")
    assert response.status_code == 200
    returned_slugs = [t["slug"] for t in response.json()["data"]]
    assert tenant_a.slug in returned_slugs
    assert tenant_b.slug not in returned_slugs


@pytest.mark.django_db
def test_tenant_detail_returns_own_tenant(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/")
    assert response.status_code == 200
    assert response.json()["data"]["slug"] == tenant_a.slug


@pytest.mark.django_db
def test_tenant_detail_cross_tenant_returns_403(user_a, tenant_b):
    response = _client_for(user_a, tenant_b).get(f"/api/tenants/t/{tenant_b.slug}/")
    assert response.status_code == 403


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 3 — Write isolation
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_change_role_cross_tenant_membership_returns_404(client_a, tenant_a, membership_in_tenant_b):
    original_role = membership_in_tenant_b.role
    response = client_a.patch(
        f"/api/tenants/t/{tenant_a.slug}/members/{membership_in_tenant_b.pk}/role/",
        {"role": UserRole.BUSINESS_OWNER},
        format="json",
    )
    assert response.status_code == 404
    membership_in_tenant_b.refresh_from_db()
    assert membership_in_tenant_b.role == original_role


@pytest.mark.django_db
def test_suspend_cross_tenant_membership_returns_404(client_a, tenant_a, membership_in_tenant_b):
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/members/{membership_in_tenant_b.pk}/suspend/")
    assert response.status_code == 404
    membership_in_tenant_b.refresh_from_db()
    assert membership_in_tenant_b.status == MembershipStatus.ACTIVE


@pytest.mark.django_db
def test_remove_cross_tenant_membership_returns_404(client_a, tenant_a, membership_in_tenant_b):
    response = client_a.delete(f"/api/tenants/t/{tenant_a.slug}/members/{membership_in_tenant_b.pk}/")
    assert response.status_code == 404
    assert TenantMembership.objects.filter(pk=membership_in_tenant_b.pk).exists() is True


@pytest.mark.django_db
def test_revoke_cross_tenant_invitation_returns_404(client_a, tenant_a, invitation_in_tenant_b):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/invitations/revoke/",
        {"invitation_id": invitation_in_tenant_b.pk},
        format="json",
    )
    assert response.status_code == 404
    invitation_in_tenant_b.refresh_from_db()
    assert invitation_in_tenant_b.status == InvitationStatus.PENDING


@pytest.mark.django_db
def test_verify_cross_tenant_domain_returns_404(client_a, tenant_a, domain_in_tenant_b):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/domains/{domain_in_tenant_b.pk}/verify/",
        {"token": domain_in_tenant_b.verification_token},
        format="json",
    )
    assert response.status_code == 404
    domain_in_tenant_b.refresh_from_db()
    assert domain_in_tenant_b.status == DomainStatus.PENDING


@pytest.mark.django_db
def test_delete_cross_tenant_domain_returns_404(client_a, tenant_a, domain_in_tenant_b):
    response = client_a.delete(f"/api/tenants/t/{tenant_a.slug}/domains/{domain_in_tenant_b.pk}/")
    assert response.status_code == 404
    assert TenantDomain.objects.filter(pk=domain_in_tenant_b.pk).exists() is True


@pytest.mark.django_db
def test_settings_update_does_not_affect_other_tenant(client_a, tenant_a, tenant_b):
    original_b_currency = tenant_b.settings.currency
    response = client_a.patch(
        f"/api/tenants/t/{tenant_a.slug}/settings/",
        {"currency": "EUR"},
        format="json",
    )
    assert response.status_code == 200
    tenant_b.settings.refresh_from_db()
    assert tenant_b.settings.currency == original_b_currency


@pytest.mark.django_db
def test_transfer_ownership_cross_tenant_membership_returns_404(client_a, tenant_a, membership_in_tenant_b):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/transfer-ownership/",
        {"membership_id": membership_in_tenant_b.pk},
        format="json",
    )
    assert response.status_code == 404
    tenant_a.refresh_from_db()
    assert tenant_a.owner_id != membership_in_tenant_b.user_id


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 4 — URL and identity manipulation
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_url_slug_from_other_tenant_rejected(client_a, tenant_a, tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_b.slug}/settings/")
    assert response.status_code in (401, 403)


@pytest.mark.django_db
def test_tenant_header_not_honored_for_cross_tenant(client_a, tenant_a, tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/", HTTP_X_TENANT_ID=str(tenant_b.pk))
    assert response.status_code == 200
    assert response.json()["data"]["slug"] == tenant_a.slug


@pytest.mark.django_db
def test_created_tenant_is_owned_by_creator(user_a):
    response = _client_for(user_a).post(
        "/api/tenants/tenants/",
        {"slug": "fresh-tenant", "name": "Fresh Tenant"},
        format="json",
    )
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["owner"] == str(user_a.pk)
    assert body["slug"] == "fresh-tenant"


@pytest.mark.django_db
def test_user_b_cannot_see_user_a_tenant_in_list(user_b, tenant_a, tenant_b):
    response = _client_for(user_b).get("/api/tenants/tenants/")
    assert response.status_code == 200
    returned_slugs = [t["slug"] for t in response.json()["data"]]
    assert tenant_b.slug in returned_slugs
    assert tenant_a.slug not in returned_slugs


@pytest.mark.django_db
def test_cross_tenant_invite_via_body_ignored(client_a, tenant_a, tenant_b):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/members/",
        {"email": "should-go-to-a@test.local", "role": UserRole.SALES_REPRESENTATIVE, "tenant": tenant_b.pk},
        format="json",
    )
    assert response.status_code == 201
    invitation = TenantInvitation.objects.filter(email="should-go-to-a@test.local").first()
    assert invitation is not None
    assert invitation.tenant_id == tenant_a.pk


@pytest.mark.django_db
def test_membership_id_from_other_tenant_never_accessible(client_a, tenant_a, membership_in_tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/{membership_in_tenant_b.pk}/")
    assert response.status_code == 404


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 5 — Envelope compliance
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_403_envelope_shape(user_a, tenant_b):
    response = _client_for(user_a, tenant_b).get(f"/api/tenants/t/{tenant_b.slug}/")
    body = response.json()
    assert set(body.keys()) == {"error"}
    assert set(body["error"].keys()) >= {"code", "message", "status"}
    assert isinstance(body["error"]["code"], str)
    assert isinstance(body["error"]["message"], str)
    assert body["error"]["status"] == 403


@pytest.mark.django_db
def test_404_envelope_shape(client_a, tenant_a, membership_in_tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/{membership_in_tenant_b.pk}/")
    body = response.json()
    assert set(body.keys()) == {"error"}
    assert body["error"]["status"] == 404


@pytest.mark.django_db
def test_403_does_not_leak_tenant_name(client_a, tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_b.slug}/")
    body_str = str(response.json())
    assert tenant_b.name not in body_str


@pytest.mark.django_db
def test_403_does_not_leak_tenant_owner_email(client_a, tenant_b):
    response = client_a.get(f"/api/tenants/t/{tenant_b.slug}/")
    body_str = str(response.json())
    assert tenant_b.owner.email not in body_str


@pytest.mark.django_db
def test_success_returns_data_envelope(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/")
    body = response.json()
    assert "data" in body


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 6 — End-to-end
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_full_invitation_flow_isolated(client_a, client_b, tenant_a, tenant_b):
    invitee = User.objects.create_user(email="invitee-e2e@test.local", username="invitee_e2e", password="test-pass-123")
    response_invite = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/members/",
        {"email": invitee.email, "role": UserRole.SALES_REPRESENTATIVE},
        format="json",
    )
    assert response_invite.status_code == 201
    raw_token = response_invite.json()["data"]["token"]

    invitee_client = _client_for(invitee)
    response_accept = invitee_client.post("/api/tenants/invitations/accept/", {"token": raw_token}, format="json")
    assert response_accept.status_code == 201
    assert response_accept.json()["data"]["role"] == UserRole.SALES_REPRESENTATIVE

    response_list_b = client_b.get(f"/api/tenants/t/{tenant_b.slug}/members/")
    returned_emails = [m["user_email"] for m in response_list_b.json()["data"]]
    assert invitee.email not in returned_emails


@pytest.mark.django_db
def test_user_a_cannot_read_any_tenant_b_endpoint(user_a, tenant_b):
    client = _client_for(user_a, tenant_b)
    endpoints = [
        f"/api/tenants/t/{tenant_b.slug}/",
        f"/api/tenants/t/{tenant_b.slug}/members/",
        f"/api/tenants/t/{tenant_b.slug}/domains/",
        f"/api/tenants/t/{tenant_b.slug}/settings/",
        f"/api/tenants/t/{tenant_b.slug}/invitations/",
        f"/api/tenants/t/{tenant_b.slug}/context/",
    ]
    for url in endpoints:
        response = client.get(url)
        assert response.status_code == 403, f"GET {url} should have been rejected"