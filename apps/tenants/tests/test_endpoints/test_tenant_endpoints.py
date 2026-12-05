import pytest


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/tenants/tenants/ — list
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_list_tenants_returns_200(global_client_a, tenant_a):
    response = global_client_a.get("/api/tenants/tenants/")
    assert response.status_code == 200
    assert "data" in response.json()
    slugs = [t["slug"] for t in response.json()["data"]]
    assert tenant_a.slug in slugs


@pytest.mark.django_db
def test_list_tenants_anonymous_returns_401_or_403(anon_client):
    response = anon_client.get("/api/tenants/tenants/")
    assert response.status_code in (401, 403)


@pytest.mark.django_db
def test_list_tenants_empty_when_no_memberships(client_for, admin_user):
    response = client_for(admin_user).get("/api/tenants/tenants/")
    assert response.status_code == 200
    assert response.json()["data"] == []


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/tenants/ — create
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_create_tenant_happy_path(global_client_a, user_a):
    response = global_client_a.post("/api/tenants/tenants/", {"slug": "new-tenant", "name": "New Tenant"}, format="json")
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["slug"] == "new-tenant"
    assert body["name"] == "New Tenant"
    assert body["owner"] == str(user_a.pk)


@pytest.mark.django_db
def test_create_tenant_duplicate_slug_returns_409(global_client_a, tenant_a):
    response = global_client_a.post("/api/tenants/tenants/", {"slug": tenant_a.slug, "name": "Dup"}, format="json")
    assert response.status_code in (409, 422)
    assert "error" in response.json()


@pytest.mark.django_db
def test_create_tenant_invalid_slug_returns_400(global_client_a):
    response = global_client_a.post("/api/tenants/tenants/", {"slug": "INVALID SLUG!", "name": "Bad"}, format="json")
    assert response.status_code == 400
    assert "error" in response.json()


@pytest.mark.django_db
def test_create_tenant_missing_fields_returns_400(global_client_a):
    response = global_client_a.post("/api/tenants/tenants/", {}, format="json")
    assert response.status_code == 400
    details = response.json()["error"].get("details", {})
    assert "slug" in details or "name" in details


@pytest.mark.django_db
def test_create_tenant_anonymous_returns_401_or_403(anon_client):
    response = anon_client.post("/api/tenants/tenants/", {"slug": "anon", "name": "Anon"}, format="json")
    assert response.status_code in (401, 403)


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/tenants/t/<slug>/ — detail
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_tenant_detail_returns_200(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/")
    assert response.status_code == 200
    body = response.json()["data"]
    assert body["slug"] == tenant_a.slug
    assert body["status"] == "active"


@pytest.mark.django_db
def test_tenant_detail_other_tenant_returns_403(client_for, user_a, tenant_b):
    response = client_for(user_a, tenant_b).get(f"/api/tenants/t/{tenant_b.slug}/")
    assert response.status_code == 403


# ═══════════════════════════════════════════════════════════════════════════════
# PATCH /api/tenants/t/<slug>/ — update
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_update_tenant_happy_path(client_a, tenant_a):
    response = client_a.patch(f"/api/tenants/t/{tenant_a.slug}/", {"name": "Renamed"}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["name"] == "Renamed"


@pytest.mark.django_db
def test_update_tenant_empty_body_returns_400(client_a, tenant_a):
    response = client_a.patch(f"/api/tenants/t/{tenant_a.slug}/", {}, format="json")
    assert response.status_code == 400


@pytest.mark.django_db
def test_update_tenant_unknown_field_returns_400(client_a, tenant_a):
    response = client_a.patch(f"/api/tenants/t/{tenant_a.slug}/", {"slug": "new-slug"}, format="json")
    assert response.status_code == 400
    assert "slug" in str(response.json())


@pytest.mark.django_db
def test_update_tenant_non_admin_returns_403(client_for, member_in_tenant_a, tenant_a):
    member = member_in_tenant_a.user
    client = client_for(member, tenant_a)
    response = client.patch(f"/api/tenants/t/{tenant_a.slug}/", {"name": "Nope"}, format="json")
    assert response.status_code == 403


@pytest.mark.django_db
def test_update_tenant_invalid_currency_returns_400(client_a, tenant_a):
    response = client_a.patch(f"/api/tenants/t/{tenant_a.slug}/", {"currency": "TOOLONG"}, format="json")
    assert response.status_code == 400


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/t/<slug>/activate/ — activate
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_activate_suspended_tenant(client_a, tenant_a):
    client_a.post(f"/api/tenants/t/{tenant_a.slug}/suspend/")
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/activate/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "active"


@pytest.mark.django_db
def test_activate_active_tenant_is_idempotent(client_a, tenant_a):
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/activate/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "active"


@pytest.mark.django_db
def test_activate_non_admin_returns_403(client_for, member_in_tenant_a, tenant_a):
    client = client_for(member_in_tenant_a.user, tenant_a)
    response = client.post(f"/api/tenants/t/{tenant_a.slug}/activate/")
    assert response.status_code == 403


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/t/<slug>/suspend/ — suspend
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_suspend_tenant_happy_path(client_a, tenant_a):
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/suspend/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "suspended"


@pytest.mark.django_db
def test_suspend_non_admin_returns_403(client_for, member_in_tenant_a, tenant_a):
    client = client_for(member_in_tenant_a.user, tenant_a)
    response = client.post(f"/api/tenants/t/{tenant_a.slug}/suspend/")
    assert response.status_code == 403


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/t/<slug>/archive/ — archive
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_archive_tenant_happy_path(client_a, tenant_a):
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/archive/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "archived"


@pytest.mark.django_db
def test_archive_then_activate_returns_400(client_a, tenant_a):
    client_a.post(f"/api/tenants/t/{tenant_a.slug}/archive/")
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/activate/")
    assert response.status_code in (400, 409, 422)


# ═══════════════════════════════════════════════════════════════════════════════
# POST /api/tenants/t/<slug>/transfer-ownership/ — transfer
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
def test_transfer_ownership_happy_path(client_a, tenant_a, admin_membership_in_tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/transfer-ownership/",
        {"membership_id": admin_membership_in_tenant_a.pk},
        format="json",
    )
    assert response.status_code == 200
    tenant_a.refresh_from_db()
    assert tenant_a.owner_id == admin_membership_in_tenant_a.user_id


@pytest.mark.django_db
def test_transfer_ownership_nonexistent_membership_returns_404(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/transfer-ownership/",
        {"membership_id": 99999},
        format="json",
    )
    assert response.status_code == 404


@pytest.mark.django_db
def test_transfer_ownership_non_owner_returns_403(client_for, admin_membership_in_tenant_a, tenant_a):
    admin = admin_membership_in_tenant_a.user
    client = client_for(admin, tenant_a)
    other = tenant_a.owner
    from apps.tenants.models import TenantMembership
    owner_membership = TenantMembership.objects.resolve_for(other, tenant_a)
    response = client.post(
        f"/api/tenants/t/{tenant_a.slug}/transfer-ownership/",
        {"membership_id": owner_membership.pk},
        format="json",
    )
    assert response.status_code == 403