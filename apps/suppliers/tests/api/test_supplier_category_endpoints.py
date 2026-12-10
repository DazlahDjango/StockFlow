# apps/suppliers/tests/api/test_supplier_category_endpoints.py

__all__ = [
    "test_list_categories",
    "test_create_category_endpoint",
    "test_retrieve_category",
    "test_update_category_endpoint",
    "test_partial_update_category",
    "test_delete_category_endpoint",
    "test_restore_category_endpoint",
    "test_move_category_endpoint",
    "test_category_tree_endpoint",
    "test_category_not_found",
]


def _payload(name="API Category", slug="api-category"):
    return {"name": name, "slug": slug}


def test_list_categories(api_client_for, owner_user, categories_url, supplier_category):
    client = api_client_for(owner_user)
    response = client.get(categories_url)
    assert response.status_code == 200


def test_create_category_endpoint(api_client_for, owner_user, categories_url):
    client = api_client_for(owner_user)
    response = client.post(categories_url, _payload(), format="json")
    assert response.status_code == 201


def test_retrieve_category(api_client_for, owner_user, categories_url, supplier_category):
    client = api_client_for(owner_user)
    response = client.get(f"{categories_url}{supplier_category.pk}/")
    assert response.status_code == 200


def test_update_category_endpoint(api_client_for, owner_user, categories_url, supplier_category):
    client = api_client_for(owner_user)
    response = client.put(
        f"{categories_url}{supplier_category.pk}/",
        {"name": "Renamed Category", "slug": supplier_category.slug},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["name"] == "Renamed Category"


def test_partial_update_category(api_client_for, owner_user, categories_url, supplier_category):
    client = api_client_for(owner_user)
    response = client.patch(f"{categories_url}{supplier_category.pk}/", {"name": "Patched"}, format="json")
    assert response.status_code == 200


def test_delete_category_endpoint(api_client_for, owner_user, categories_url, supplier_category):
    client = api_client_for(owner_user)
    response = client.delete(f"{categories_url}{supplier_category.pk}/")
    assert response.status_code == 204


def test_restore_category_endpoint(api_client_for, owner_user, categories_url, supplier_category):
    supplier_category.soft_delete()
    client = api_client_for(owner_user)
    response = client.post(f"{categories_url}{supplier_category.pk}/restore/", format="json")
    assert response.status_code == 200


def test_move_category_endpoint(api_client_for, owner_user, categories_url, supplier_category):
    from apps.suppliers.tests.factories import SupplierCategoryFactory
    parent = SupplierCategoryFactory(tenant=supplier_category.tenant)
    client = api_client_for(owner_user)
    response = client.post(f"{categories_url}{supplier_category.pk}/move/", {"parent_id": parent.pk}, format="json")
    assert response.status_code == 200


def test_category_tree_endpoint(api_client_for, owner_user, categories_url, supplier_category):
    client = api_client_for(owner_user)
    response = client.get(f"{categories_url}tree/")
    assert response.status_code == 200


def test_category_not_found(api_client_for, owner_user, categories_url):
    client = api_client_for(owner_user)
    response = client.get(f"{categories_url}999999999/")
    assert response.status_code == 404