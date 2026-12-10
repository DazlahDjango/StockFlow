# apps/suppliers/tests/api/test_supplier_lookup_endpoints.py

__all__ = [
    "test_lookup_endpoint",
    "test_search_endpoint",
    "test_summary_endpoint",
    "test_summary_not_found",
]


def test_lookup_endpoint(api_client_for, owner_user, lookup_url, supplier):
    supplier.status = "active"
    supplier.save()
    client = api_client_for(owner_user)
    response = client.get(f"{lookup_url}lookup/", {"q": supplier.name})
    assert response.status_code == 200


def test_search_endpoint(api_client_for, owner_user, lookup_url, supplier):
    client = api_client_for(owner_user)
    response = client.get(f"{lookup_url}search/", {"q": supplier.name})
    assert response.status_code == 200


def test_summary_endpoint(api_client_for, owner_user, lookup_url, supplier):
    client = api_client_for(owner_user)
    response = client.get(f"{lookup_url}{supplier.pk}/summary/")
    assert response.status_code == 200
    assert response.data["id"] == supplier.pk


def test_summary_not_found(api_client_for, owner_user, lookup_url):
    client = api_client_for(owner_user)
    response = client.get(f"{lookup_url}999999999/summary/")
    assert response.status_code == 404