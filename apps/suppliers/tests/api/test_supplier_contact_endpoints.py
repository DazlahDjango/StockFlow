# apps/suppliers/tests/api/test_supplier_contact_endpoints.py

__all__ = [
    "test_list_contacts",
    "test_create_contact_endpoint",
    "test_retrieve_contact",
    "test_update_contact_endpoint",
    "test_partial_update_contact",
    "test_delete_contact_endpoint",
    "test_restore_contact_endpoint",
    "test_set_primary_contact_endpoint",
    "test_unset_primary_contact_endpoint",
    "test_contact_not_found",
]


def _payload(name="API Contact", email="api-contact@vendor.local"):
    return {"name": name, "email": email}


def test_list_contacts(api_client_for, owner_user, contacts_url, supplier_contact):
    client = api_client_for(owner_user)
    response = client.get(contacts_url)
    assert response.status_code == 200


def test_create_contact_endpoint(api_client_for, owner_user, contacts_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(contacts_url, _payload(email=f"create-{supplier.pk}@vendor.local"), format="json")
    assert response.status_code == 201


def test_retrieve_contact(api_client_for, owner_user, contacts_url, supplier_contact):
    client = api_client_for(owner_user)
    response = client.get(f"{contacts_url}{supplier_contact.pk}/")
    assert response.status_code == 200
    assert response.data["id"] == supplier_contact.pk


def test_update_contact_endpoint(api_client_for, owner_user, contacts_url, supplier_contact):
    client = api_client_for(owner_user)
    response = client.put(f"{contacts_url}{supplier_contact.pk}/", {"name": "Updated"}, format="json")
    assert response.status_code == 200
    assert response.data["name"] == "Updated"


def test_partial_update_contact(api_client_for, owner_user, contacts_url, supplier_contact):
    client = api_client_for(owner_user)
    response = client.patch(f"{contacts_url}{supplier_contact.pk}/", {"title": "Buyer"}, format="json")
    assert response.status_code == 200
    assert response.data["title"] == "Buyer"


def test_delete_contact_endpoint(api_client_for, owner_user, contacts_url, supplier_contact):
    client = api_client_for(owner_user)
    response = client.delete(f"{contacts_url}{supplier_contact.pk}/")
    assert response.status_code == 204


def test_restore_contact_endpoint(api_client_for, owner_user, contacts_url, supplier_contact):
    supplier_contact.soft_delete()
    client = api_client_for(owner_user)
    response = client.post(f"{contacts_url}{supplier_contact.pk}/restore/", format="json")
    assert response.status_code == 200


def test_set_primary_contact_endpoint(api_client_for, owner_user, contacts_url, supplier_contact):
    client = api_client_for(owner_user)
    response = client.post(f"{contacts_url}{supplier_contact.pk}/primary/set/", format="json")
    assert response.status_code == 200
    assert response.data["is_primary"] is True


def test_unset_primary_contact_endpoint(api_client_for, owner_user, contacts_url, supplier_contact):
    supplier_contact.is_primary = True
    supplier_contact.save()
    client = api_client_for(owner_user)
    response = client.post(f"{contacts_url}{supplier_contact.pk}/primary/unset/", format="json")
    assert response.status_code == 200
    assert response.data["is_primary"] is False


def test_contact_not_found(api_client_for, owner_user, contacts_url):
    client = api_client_for(owner_user)
    response = client.get(f"{contacts_url}999999999/")
    assert response.status_code == 404