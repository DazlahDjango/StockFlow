import pytest

from apps.tenants.services import add_domain


@pytest.mark.django_db
def test_list_domains_returns_200(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/domains/")
    assert response.status_code == 200
    assert response.json()["data"] == []


@pytest.mark.django_db
def test_add_domain_happy_path(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/domains/",
        {"hostname": "api-test.example.com"},
        format="json",
    )
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["hostname"] == "api-test.example.com"
    assert body["status"] == "pending"
    assert "verification_token" in body


@pytest.mark.django_db
def test_add_domain_duplicate_returns_409_or_422(client_a, tenant_a):
    client_a.post(f"/api/tenants/t/{tenant_a.slug}/domains/", {"hostname": "dup-api.example.com"}, format="json")
    response = client_a.post(f"/api/tenants/t/{tenant_a.slug}/domains/", {"hostname": "dup-api.example.com"}, format="json")
    assert response.status_code in (409, 422)


@pytest.mark.django_db
def test_add_domain_invalid_hostname_returns_400(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/domains/",
        {"hostname": "not a valid hostname!!!"},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_verify_domain_happy_path(client_a, tenant_a):
    domain = add_domain(actor=tenant_a.owner, tenant=tenant_a, hostname="verify-api.example.com")
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/domains/{domain.pk}/verify/",
        {"token": domain.verification_token},
        format="json",
    )
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "verified"


@pytest.mark.django_db
def test_verify_wrong_token_returns_400_or_422(client_a, tenant_a):
    domain = add_domain(actor=tenant_a.owner, tenant=tenant_a, hostname="fail-api.example.com")
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/domains/{domain.pk}/verify/",
        {"token": "wrong-token"},
        format="json",
    )
    assert response.status_code in (400, 422)


@pytest.mark.django_db
def test_verify_nonexistent_domain_returns_404(client_a, tenant_a):
    response = client_a.post(
        f"/api/tenants/t/{tenant_a.slug}/domains/99999/verify/",
        {"token": "whatever"},
        format="json",
    )
    assert response.status_code == 404


@pytest.mark.django_db
def test_delete_domain_returns_204(client_a, tenant_a):
    domain = add_domain(actor=tenant_a.owner, tenant=tenant_a, hostname="delete-api.example.com")
    response = client_a.delete(f"/api/tenants/t/{tenant_a.slug}/domains/{domain.pk}/")
    assert response.status_code == 204