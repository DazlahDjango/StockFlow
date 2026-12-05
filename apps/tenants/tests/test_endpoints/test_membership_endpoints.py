import pytest

from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus
from apps.tenants.models import TenantMembership
from apps.tenants.services import invite_member


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/tenants/t/<slug>/members/ — list
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_list_members_returns_200(client_a, tenant_a, member_in_tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/")
    assert response.status_code == 200
    ids = [m["id"] for m in response.json()["data"]]
    assert member_in_tenant_a.pk in ids


@pytest.mark.django_db
def test_list_members_other_tenant_returns_403(client_for, user_a, tenant_b):
    response = client_for(user_a, tenant_b).get(f"/api/tenants/t/{tenant_b.slug}/members/")
    assert response.status_code == 403


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/t/<slug>/members/ — invite
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_invite_member_happy_path(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/members/",
        {"email": "invitee-api@test.local", "role": "sales_representative"},
        format="json",
    )
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["email"] == "invitee-api@test.local"
    assert body["status"] == "pending"
    assert "token" in body


@pytest.mark.django_db
def test_invite_member_invalid_email_returns_400(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/members/",
        {"email": "not-an-email", "role": "sales_representative"},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_invite_member_invalid_role_returns_400(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/members/",
        {"email": "x@test.local", "role": "super_king"},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_invite_member_non_admin_returns_403(client_for, member_in_tenant_a, tenant_a):
    client = client_for(member_in_tenant_a.user, tenant_a)
    response = client.post(
        f"/api/tenants/t/{tenant_a.slug}/members/",
        {"email": "blocked@test.local", "role": "sales_representative"},
        format="json",
    )
    assert response.status_code == 403


@pytest.mark.django_db
def test_invite_existing_member_returns_409_or_422(client_a, tenant_a, member_in_tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/members/",
        {"email": member_in_tenant_a.user.email, "role": "sales_representative"},
        format="json",
    )
    assert response.status_code in (409, 422)


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/tenants/t/<slug>/members/<id>/ — detail
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_member_detail_returns_200(client_a, tenant_a, member_in_tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/")
    assert response.status_code == 200
    assert response.json()["data"]["id"] == member_in_tenant_a.pk


@pytest.mark.django_db
def test_member_detail_nonexistent_returns_404(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/99999/")
    assert response.status_code == 404


# ═══════════════════════════════════════════════════════════════════════════════
# PATCH /api/tenants/t/<slug>/members/<id>/role/ — change role
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_change_role_happy_path(client_a, tenant_a, member_in_tenant_a):
    response = client_a.patch(
        f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/role/",
        {"role": "operations_manager"},
        format="json",
    )
    assert response.status_code == 200
    assert response.json()["data"]["role"] == "operations_manager"


@pytest.mark.django_db
def test_change_role_invalid_role_returns_400(client_a, tenant_a, member_in_tenant_a):
    response = client_a.patch(
        f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/role/",
        {"role": "not_a_role"},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_change_role_non_admin_returns_403(client_for, member_in_tenant_a, tenant_a):
    client = client_for(member_in_tenant_a.user, tenant_a)
    response = client.patch(
        f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/role/",
        {"role": "operations_manager"},
        format="json",
    )
    assert response.status_code == 403


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/t/<slug>/members/<id>/suspend/ — suspend
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_suspend_member_happy_path(client_a, tenant_a, member_in_tenant_a):
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/suspend/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "suspended"


@pytest.mark.django_db
def test_suspend_last_owner_returns_422(client_a, tenant_a, user_a):
    owner_membership = TenantMembership.objects.resolve_for(user_a, tenant_a)
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/members/{owner_membership.pk}/suspend/")
    assert response.status_code in (409, 422)


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/t/<slug>/members/<id>/reactivate/ — reactivate
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_reactivate_member_happy_path(client_a, tenant_a, member_in_tenant_a):
    client_a.post(f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/suspend/")
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/reactivate/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "active"


@pytest.mark.django_db
def test_reactivate_removed_member_returns_400(client_a, tenant_a, member_in_tenant_a):
    client_a.delete(f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/")
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/reactivate/")
    assert response.status_code in (400, 422)


# ═══════════════════════════════════════════════════════════════════════════════
# DELETE /api/tenants/t/<slug>/members/<id>/ — remove
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_remove_member_returns_204(client_a, tenant_a, member_in_tenant_a):
    response = client_a.delete(f"/api/tenants/t/{tenant_a.slug}/members/{member_in_tenant_a.pk}/")
    assert response.status_code == 204


@pytest.mark.django_db
def test_remove_last_owner_returns_422(client_a, tenant_a, user_a):
    owner_membership = TenantMembership.objects.resolve_for(user_a, tenant_a)
    response = client_a.delete(f"/api/tenants/t/{tenant_a.slug}/members/{owner_membership.pk}/")
    assert response.status_code in (409, 422)