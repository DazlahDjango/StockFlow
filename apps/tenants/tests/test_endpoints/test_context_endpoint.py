import pytest


@pytest.mark.django_db
def test_context_returns_200(client_a, tenant_a):
    response = client_a.get(f"/api/tenants/t/{tenant_a.slug}/context/")
    assert response.status_code == 200
    body = response.json()["data"]
    assert body["tenant"]["slug"] == tenant_a.slug
    assert body["membership"]["role"] == "business_owner"
    assert isinstance(body["permissions"], list)


@pytest.mark.django_db
def test_context_for_member_reflects_role(client_for, tenant_a, member_in_tenant_a):
    client = client_for(member_in_tenant_a.user, tenant_a)
    response = client.get(f"/api/tenants/t/{tenant_a.slug}/context/")
    assert response.status_code == 200
    assert response.json()["data"]["membership"]["role"] == "sales_representative"


@pytest.mark.django_db
def test_context_anonymous_returns_401_or_403(anon_client, tenant_a):
    response = anon_client.get(f"/api/tenants/t/{tenant_a.slug}/context/")
    assert response.status_code in (401, 403)