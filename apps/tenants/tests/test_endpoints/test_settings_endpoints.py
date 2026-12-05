import pytest


@pytest.mark.django_db
def test_get_settings_returns_200(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/settings/")
    assert response.status_code == 200
    body = response.json()["data"]
    assert "currency" in body
    assert "allow_negative_stock" in body


@pytest.mark.django_db
def test_patch_settings_happy_path(client_a, tenant_a):
    response = client_a.patch(
        f"/api/tenants/t/{tenant_a.slug}/settings/",
        {"allow_negative_stock": True, "currency": "USD"},
        format="json",
    )
    assert response.status_code == 200
    assert response.json()["data"]["allow_negative_stock"] is True
    assert response.json()["data"]["currency"] == "USD"


@pytest.mark.django_db
def test_patch_settings_empty_body_returns_400(client_a, tenant_a):
    response = client_a.patch(f"/api/tenants/t/{tenant_a.slug}/settings/", {}, format="json")
    assert response.status_code == 400


@pytest.mark.django_db
def test_patch_settings_unknown_field_ignored_or_rejected(client_a, tenant_a):
    response = client_a.patch(
        f"/api/tenants/t/{tenant_a.slug}/settings/",
        {"unknown_setting": "value"},
        format="json",
    )
    # DRF ignores unknown fields by default; if rejected, expect 400.
    assert response.status_code in (200, 400)


@pytest.mark.django_db
def test_patch_settings_non_admin_returns_403(client_for, member_in_tenant_a, tenant_a):
    client = client_for(member_in_tenant_a.user, tenant_a)
    response = client.patch(
        f"/api/tenants/t/{tenant_a.slug}/settings/",
        {"allow_negative_stock": True},
        format="json",
    )
    assert response.status_code == 403


@pytest.mark.django_db
def test_reset_settings_happy_path(client_a, tenant_a):
    client_a.patch(f"/api/tenants/t/{tenant_a.slug}/settings/", {"currency": "USD"}, format="json")
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/settings/reset/", {}, format="json")
    assert response.status_code == 200


@pytest.mark.django_db
def test_reset_settings_specific_fields(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/settings/reset/",
        {"fields": ["currency"]},
        format="json",
    )
    assert response.status_code == 200


@pytest.mark.django_db
def test_reset_settings_invalid_field_returns_400(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/settings/reset/",
        {"fields": ["bogus_field"]},
        format="json",
    )
    assert response.status_code == 400