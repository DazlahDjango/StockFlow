# apps/suppliers/tests/api/test_supplier_endpoints.py

import pytest

__all__ = [
    "test_list_suppliers",
    "test_list_suppliers_pagination_shape",
    "test_list_suppliers_filters_by_status",
    "test_list_suppliers_filters_by_search",
    "test_create_supplier_endpoint",
    "test_create_supplier_rejects_duplicate_code",
    "test_retrieve_supplier",
    "test_retrieve_supplier_not_found",
    "test_update_supplier",
    "test_partial_update_supplier",
    "test_delete_supplier_endpoint",
    "test_soft_delete_supplier",
    "test_bulk_update_suppliers_endpoint",
    "test_activate_supplier",
    "test_deactivate_supplier",
    "test_block_supplier",
    "test_unblock_supplier",
    "test_archive_supplier",
    "test_restore_supplier",
    "test_change_supplier_status",
    "test_set_and_unset_preferred",
    "test_add_and_remove_capability",
    "test_add_and_remove_tag",
    "test_set_metadata",
    "test_link_and_unlink_categories",
    "test_search_suppliers_endpoint",
    "test_lookup_suppliers_endpoint",
]


def _payload(name="API Supplier", code="API-001", slug="api-supplier"):
    return {"name": name, "code": code, "slug": slug}


def test_list_suppliers(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.get(suppliers_url)
    assert response.status_code == 200
    assert response.data["count"] >= 1


def test_list_suppliers_pagination_shape(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.get(suppliers_url, {"page": 1, "page_size": 5})
    assert response.status_code == 200
    for key in ("count", "page", "page_size", "pages", "results"):
        assert key in response.data


def test_list_suppliers_filters_by_status(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.get(suppliers_url, {"status": "draft"})
    assert response.status_code == 200
    assert all(s["status"] == "draft" for s in response.data["results"])


def test_list_suppliers_filters_by_search(api_client_for, owner_user, suppliers_url, supplier):
    supplier.name = "Unique Lookup"
    supplier.save()
    client = api_client_for(owner_user)
    response = client.get(suppliers_url, {"search": "Unique Lookup"})
    assert response.status_code == 200
    assert any(s["name"] == "Unique Lookup" for s in response.data["results"])


def test_create_supplier_endpoint(api_client_for, owner_user, suppliers_url):
    client = api_client_for(owner_user)
    response = client.post(suppliers_url, _payload(code="API-CREATE"), format="json")
    assert response.status_code == 201
    assert response.data["code"] == "API-CREATE"


def test_create_supplier_rejects_duplicate_code(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(suppliers_url, _payload(code=supplier.code), format="json")
    assert response.status_code == 409


def test_retrieve_supplier(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.get(f"{suppliers_url}{supplier.pk}/")
    assert response.status_code == 200
    assert response.data["id"] == supplier.pk


def test_retrieve_supplier_not_found(api_client_for, owner_user, suppliers_url):
    client = api_client_for(owner_user)
    response = client.get(f"{suppliers_url}999999999/")
    assert response.status_code == 404


def test_update_supplier(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.put(
        f"{suppliers_url}{supplier.pk}/",
        {"name": "Updated Name", "code": supplier.code, "slug": supplier.slug},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["name"] == "Updated Name"


def test_partial_update_supplier(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.patch(f"{suppliers_url}{supplier.pk}/", {"name": "Patched Name"}, format="json")
    assert response.status_code == 200
    assert response.data["name"] == "Patched Name"


def test_delete_supplier_endpoint(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.delete(f"{suppliers_url}{supplier.pk}/")
    assert response.status_code == 204


def test_soft_delete_supplier(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/soft-delete/", format="json")
    assert response.status_code == 204


def test_bulk_update_suppliers_endpoint(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(
        f"{suppliers_url}bulk-update/",
        {"updates": [{"id": supplier.pk, "risk_level": "medium"}]},
        format="json",
    )
    assert response.status_code == 200
    assert response.data[0]["risk_level"] == "medium"


def test_activate_supplier(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/activate/", format="json")
    assert response.status_code == 200
    assert response.data["status"] == "active"


def test_deactivate_supplier(api_client_for, owner_user, suppliers_url, supplier):
    supplier.status = "active"
    supplier.save()
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/deactivate/", format="json")
    assert response.status_code == 200
    assert response.data["status"] == "inactive"


def test_block_supplier(api_client_for, owner_user, suppliers_url, supplier):
    supplier.status = "active"
    supplier.save()
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/block/", {"reason": "Test"}, format="json")
    assert response.status_code == 200
    assert response.data["status"] == "blocked"


def test_unblock_supplier(api_client_for, owner_user, suppliers_url, supplier):
    supplier.status = "blocked"
    supplier.save()
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/unblock/", format="json")
    assert response.status_code == 200


def test_archive_supplier(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/archive/", format="json")
    assert response.status_code == 200
    assert response.data["status"] == "archived"


def test_restore_supplier(api_client_for, owner_user, suppliers_url, supplier):
    supplier.status = "archived"
    supplier.save()
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/restore/", format="json")
    assert response.status_code == 200
    assert response.data["status"] == "draft"


def test_change_supplier_status(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/status/", {"status": "active"}, format="json")
    assert response.status_code == 200
    assert response.data["status"] == "active"


def test_set_and_unset_preferred(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    set_response = client.post(f"{suppliers_url}{supplier.pk}/preferred/set/", format="json")
    assert set_response.status_code == 200
    assert set_response.data["is_preferred"] is True
    unset_response = client.post(f"{suppliers_url}{supplier.pk}/preferred/unset/", format="json")
    assert unset_response.status_code == 200
    assert unset_response.data["is_preferred"] is False


def test_add_and_remove_capability(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    add_response = client.post(f"{suppliers_url}{supplier.pk}/capabilities/add/", {"capability": "import"}, format="json")
    assert add_response.status_code == 200
    assert "import" in add_response.data["capabilities"]
    remove_response = client.post(f"{suppliers_url}{supplier.pk}/capabilities/remove/", {"capability": "import"}, format="json")
    assert remove_response.status_code == 200


def test_add_and_remove_tag(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    add_response = client.post(f"{suppliers_url}{supplier.pk}/tags/add/", {"tag": "vip"}, format="json")
    assert add_response.status_code == 200
    assert "vip" in add_response.data["tags"]
    remove_response = client.post(f"{suppliers_url}{supplier.pk}/tags/remove/", {"tag": "vip"}, format="json")
    assert remove_response.status_code == 200


def test_set_metadata(api_client_for, owner_user, suppliers_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(f"{suppliers_url}{supplier.pk}/metadata/", {"custom_fields": {"region": "east"}}, format="json")
    assert response.status_code == 200
    assert response.data["custom_fields"] == {"region": "east"}


def test_link_and_unlink_categories(api_client_for, owner_user, suppliers_url, supplier, supplier_category):
    client = api_client_for(owner_user)
    link_response = client.post(f"{suppliers_url}{supplier.pk}/categories/link/", {"category_ids": [supplier_category.pk]}, format="json")
    assert link_response.status_code == 200
    unlink_response = client.post(f"{suppliers_url}{supplier.pk}/categories/unlink/", {"category_ids": [supplier_category.pk]}, format="json")
    assert unlink_response.status_code == 200


def test_search_suppliers_endpoint(api_client_for, owner_user, suppliers_url, supplier):
    supplier.name = "Searchable Supplier"
    supplier.save()
    client = api_client_for(owner_user)
    response = client.get(f"{suppliers_url}search/", {"q": "Searchable"})
    assert response.status_code == 200


def test_lookup_suppliers_endpoint(api_client_for, owner_user, suppliers_url, supplier):
    supplier.status = "active"
    supplier.save()
    client = api_client_for(owner_user)
    response = client.get(f"{suppliers_url}lookup/", {"q": supplier.name})
    assert response.status_code == 200