import pytest


NO_500 = (200, 201, 204, 400, 401, 403, 404, 409, 415, 422)


@pytest.mark.django_db
def test_get_tenant_with_sql_injection_slug_does_not_500(client_a):
    response = client_a.get("/api/tenants/t/'; DROP TABLE tenants_tenant; --/")
    assert response.status_code in NO_500
    assert response.status_code < 500


@pytest.mark.django_db
def test_get_tenant_with_unicode_slug_does_not_500(client_a):
    response = client_a.get("/api/tenants/t/\u00e9\u00e8\u00ea/")
    assert response.status_code < 500


@pytest.mark.django_db
def test_get_tenant_with_very_long_slug_does_not_500(client_a):
    response = client_a.get("/api/tenants/t/" + ("a" * 300) + "/")
    assert response.status_code < 500


@pytest.mark.django_db
def test_post_tenant_with_null_body_does_not_500(global_client_a):
    response = global_client_a.post("/api/tenants/tenants/", None, format="json")
    assert response.status_code < 500


@pytest.mark.django_db
def test_post_tenant_with_wrong_types_does_not_500(global_client_a):
    response = global_client_a.post("/api/tenants/tenants/", {"slug": 123, "name": ["list"]}, format="json")
    assert response.status_code < 500


@pytest.mark.django_db
def test_patch_tenant_with_null_body_does_not_500(client_a, tenant_a):
    response = client_a.patch(f"/api/tenants/t/{tenant_a.slug}/", None, format="json")
    assert response.status_code < 500


@pytest.mark.django_db
def test_member_id_with_huge_int_does_not_500(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/999999999999999999999/")
    assert response.status_code < 500


@pytest.mark.django_db
def test_member_id_with_negative_int_does_not_500(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/members/-1/")
    assert response.status_code < 500


@pytest.mark.django_db
def test_invite_with_missing_body_does_not_500(client_a, tenant_a):
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/members/", None, format="json")
    assert response.status_code < 500


@pytest.mark.django_db
def test_transfer_ownership_with_string_membership_id_does_not_500(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/transfer-ownership/",
        {"membership_id": "not-a-number"},
        format="json",
    )
    assert response.status_code < 500


@pytest.mark.django_db
def test_verify_domain_with_missing_token_does_not_500(client_a, tenant_a):
    from apps.tenants.services import add_domain
    domain = add_domain(actor=tenant_a.owner, tenant=tenant_a, hostname="missing-token.example.com")
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/domains/{domain.pk}/verify/", {}, format="json")
    assert response.status_code < 500


@pytest.mark.django_db
def test_invalid_content_type_does_not_500(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/members/",
        "this is not json",
        content_type="application/json",
    )
    assert response.status_code < 500


@pytest.mark.django_db
def test_unsupported_method_returns_405_not_500(client_a, tenant_a):
    response = client_a.put(f"/api/tenants/t/{tenant_a.slug}/")
    assert response.status_code in (405, 400)
    assert response.status_code < 500