# apps/suppliers/tests/api/test_supplier_address_endpoints.py

__all__ = [
    "test_list_addresses",
    "test_create_address_endpoint",
    "test_retrieve_address",
    "test_update_address_endpoint",
    "test_partial_update_address",
    "test_delete_address_endpoint",
    "test_restore_address_endpoint",
    "test_set_default_address_endpoint",
    "test_unset_default_address_endpoint",
    "test_address_not_found",
]


def _payload():
    return {"line1": "42 Test Road", "city": "Nairobi", "country": "KE", "address_type": "shipping"}


def test_list_addresses(api_client_for, owner_user, addresses_url, supplier_address):
    client = api_client_for(owner_user)
    response = client.get(addresses_url)
    assert response.status_code == 200


def test_create_address_endpoint(api_client_for, owner_user, addresses_url):
    client = api_client_for(owner_user)
    response = client.post(addresses_url, _payload(), format="json")
    assert response.status_code == 201


def test_retrieve_address(api_client_for, owner_user, addresses_url, supplier_address):
    client = api_client_for(owner_user)
    response = client.get(f"{addresses_url}{supplier_address.pk}/")
    assert response.status_code == 200


def test_update_address_endpoint(api_client_for, owner_user, addresses_url, supplier_address):
    client = api_client_for(owner_user)
    response = client.put(
        f"{addresses_url}{supplier_address.pk}/",
        {"line1": "Updated", "city": "Mombasa", "country": "KE", "address_type": "billing"},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["city"] == "Mombasa"


def test_partial_update_address(api_client_for, owner_user, addresses_url, supplier_address):
    client = api_client_for(owner_user)
    response = client.patch(f"{addresses_url}{supplier_address.pk}/", {"city": "Kisumu"}, format="json")
    assert response.status_code == 200
    assert response.data["city"] == "Kisumu"


def test_delete_address_endpoint(api_client_for, owner_user, addresses_url, supplier_address):
    client = api_client_for(owner_user)
    response = client.delete(f"{addresses_url}{supplier_address.pk}/")
    assert response.status_code == 204


def test_restore_address_endpoint(api_client_for, owner_user, addresses_url, supplier_address):
    supplier_address.soft_delete()
    client = api_client_for(owner_user)
    response = client.post(f"{addresses_url}{supplier_address.pk}/restore/", format="json")
    assert response.status_code == 200


def test_set_default_address_endpoint(api_client_for, owner_user, addresses_url, supplier_address):
    client = api_client_for(owner_user)
    response = client.post(f"{addresses_url}{supplier_address.pk}/default/set/", format="json")
    assert response.status_code == 200
    assert response.data["is_default"] is True


def test_unset_default_address_endpoint(api_client_for, owner_user, addresses_url, supplier_address):
    supplier_address.is_default = True
    supplier_address.save()
    client = api_client_for(owner_user)
    response = client.post(f"{addresses_url}{supplier_address.pk}/default/unset/", format="json")
    assert response.status_code == 200
    assert response.data["is_default"] is False


def test_address_not_found(api_client_for, owner_user, addresses_url):
    client = api_client_for(owner_user)
    response = client.get(f"{addresses_url}999999999/")
    assert response.status_code == 404