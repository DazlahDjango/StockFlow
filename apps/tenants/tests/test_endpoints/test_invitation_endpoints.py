import pytest

from apps.tenants.services import invite_member


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/tenants/t/<slug>/invitations/ — list
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_list_invitations_returns_200(client_a, tenant_a):
    invite_member(actor=tenant_a.owner, tenant=tenant_a, email="listinv@test.local", role="sales_representative")
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/invitations/")
    assert response.status_code == 200
    emails = [i["email"] for i in response.json()["data"]]
    assert "listinv@test.local" in emails


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/t/<slug>/invitations/revoke/ — revoke
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_revoke_invitation_happy_path(client_a, tenant_a):
    invitation, _ = invite_member(actor=tenant_a.owner, tenant=tenant_a, email="rev@test.local", role="sales_representative")
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/invitations/revoke/",
        {"invitation_id": invitation.pk},
        format="json",
    )
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "revoked"


@pytest.mark.django_db
def test_revoke_nonexistent_returns_404(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/invitations/revoke/",
        {"invitation_id": 99999},
        format="json",
    )
    assert response.status_code == 404


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/invitations/accept/ — accept (no tenant prefix)
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_accept_invitation_happy_path(client_for, tenant_a):
    from apps.accounts.models import User
    invitee = User.objects.create_user(email="accept-api@test.local", username="accept_api", password="test-pass-123")
    _, raw_token = invite_member(actor=tenant_a.owner, tenant=tenant_a, email=invitee.email, role="sales_representative")
    client = client_for(invitee)
    response = client.post("/api/tenants/invitations/accept/", {"token": raw_token}, format="json")
    assert response.status_code == 201
    assert response.json()["data"]["role"] == "sales_representative"


@pytest.mark.django_db
def test_accept_invalid_token_returns_404(global_client_a):
    response = global_client_a.post("/api/tenants/invitations/accept/", {"token": "not-a-real-token-value-0000"}, format="json")
    assert response.status_code in (404, 400)


@pytest.mark.django_db
def test_accept_anonymous_returns_401_or_403(anon_client):
    response = anon_client.post("/api/tenants/invitations/accept/", {"token": "x" * 64}, format="json")
    assert response.status_code in (401, 403)


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/invitations/decline/ — decline (no tenant prefix)
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_decline_invitation_happy_path(client_for, tenant_a):
    from apps.accounts.models import User
    invitee = User.objects.create_user(email="decline-api@test.local", username="decline_api", password="test-pass-123")
    _, raw_token = invite_member(actor=tenant_a.owner, tenant=tenant_a, email=invitee.email, role="sales_representative")
    client = client_for(invitee)
    response = client.post("/api/tenants/invitations/decline/", {"token": raw_token}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "declined"