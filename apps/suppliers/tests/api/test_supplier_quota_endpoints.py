# apps/suppliers/tests/api/test_supplier_quota_endpoints.py

from apps.suppliers.constants import SupplierQuotaKey

__all__ = [
    "test_list_quotas",
    "test_retrieve_quota",
    "test_set_quota_limit",
    "test_set_quota_usage",
    "test_increment_quota",
    "test_decrement_quota",
    "test_reset_quota",
    "test_has_capacity_endpoint",
    "test_quota_snapshot",
    "test_ensure_default_quotas",
]


def test_list_quotas(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.get(quotas_url)
    assert response.status_code == 200


def test_retrieve_quota(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.get(f"{quotas_url}{SupplierQuotaKey.MAX_SUPPLIERS}/")
    assert response.status_code == 200


def test_set_quota_limit(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.post(f"{quotas_url}{SupplierQuotaKey.MAX_SUPPLIERS}/limit/", {"limit": 500}, format="json")
    assert response.status_code == 200


def test_set_quota_usage(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.post(f"{quotas_url}{SupplierQuotaKey.MAX_SUPPLIERS}/usage/", {"used": 10}, format="json")
    assert response.status_code == 200


def test_increment_quota(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.post(f"{quotas_url}{SupplierQuotaKey.MAX_SUPPLIERS}/increment/", format="json")
    assert response.status_code == 200


def test_decrement_quota(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.post(f"{quotas_url}{SupplierQuotaKey.MAX_SUPPLIERS}/decrement/", format="json")
    assert response.status_code == 200


def test_reset_quota(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.post(f"{quotas_url}{SupplierQuotaKey.MAX_SUPPLIERS}/reset/", format="json")
    assert response.status_code == 200


def test_has_capacity_endpoint(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.get(f"{quotas_url}{SupplierQuotaKey.MAX_SUPPLIERS}/has-capacity/")
    assert response.status_code == 200
    assert "has_capacity" in response.data


def test_quota_snapshot(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.get(f"{quotas_url}snapshot/")
    assert response.status_code == 200


def test_ensure_default_quotas(api_client_for, owner_user, quotas_url):
    client = api_client_for(owner_user)
    response = client.post(f"{quotas_url}ensure-defaults/", format="json")
    assert response.status_code == 200