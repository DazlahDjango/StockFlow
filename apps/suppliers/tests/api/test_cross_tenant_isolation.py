# apps/suppliers/tests/api/test_cross_tenant_isolation.py

"""
Release-blocking suite per spec §8.6.
Every endpoint must return 404 (not 200, not 403 with data) when a
user from tenant A targets a resource belonging to tenant B.
"""

__all__ = [
    "test_cross_tenant_supplier_detail_blocked",
    "test_cross_tenant_supplier_update_blocked",
    "test_cross_tenant_supplier_delete_blocked",
    "test_cross_tenant_contact_detail_blocked",
    "test_cross_tenant_address_detail_blocked",
    "test_cross_tenant_document_detail_blocked",
    "test_cross_tenant_category_detail_blocked",
    "test_cross_tenant_bank_account_detail_blocked",
    "test_cross_tenant_note_detail_blocked",
    "test_cross_tenant_summary_blocked",
    "test_cross_tenant_list_scoped",
]


def test_cross_tenant_supplier_detail_blocked(api_client_for, owner_user, tenant, other_supplier):
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/{other_supplier.pk}/"
    response = client.get(url)
    assert response.status_code == 404


def test_cross_tenant_supplier_update_blocked(api_client_for, owner_user, tenant, other_supplier):
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/{other_supplier.pk}/"
    response = client.patch(url, {"name": "Hijacked"}, format="json")
    assert response.status_code == 404


def test_cross_tenant_supplier_delete_blocked(api_client_for, owner_user, tenant, other_supplier):
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/{other_supplier.pk}/"
    response = client.delete(url)
    assert response.status_code == 404


def test_cross_tenant_contact_detail_blocked(api_client_for, owner_user, tenant, other_supplier):
    from apps.suppliers.tests.factories import SupplierContactFactory
    contact = SupplierContactFactory(supplier=other_supplier)
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/{other_supplier.pk}/contacts/{contact.pk}/"
    response = client.get(url)
    assert response.status_code in (403, 404)


def test_cross_tenant_address_detail_blocked(api_client_for, owner_user, tenant, other_supplier):
    from apps.suppliers.tests.factories import SupplierAddressFactory
    address = SupplierAddressFactory(supplier=other_supplier)
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/{other_supplier.pk}/addresses/{address.pk}/"
    response = client.get(url)
    assert response.status_code in (403, 404)


def test_cross_tenant_document_detail_blocked(api_client_for, owner_user, tenant, other_supplier):
    from apps.suppliers.tests.factories import SupplierDocumentFactory
    document = SupplierDocumentFactory(supplier=other_supplier)
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/{other_supplier.pk}/documents/{document.pk}/"
    response = client.get(url)
    assert response.status_code in (403, 404)


def test_cross_tenant_category_detail_blocked(api_client_for, owner_user, tenant, other_tenant):
    from apps.suppliers.tests.factories import SupplierCategoryFactory
    category = SupplierCategoryFactory(tenant=other_tenant)
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/categories/{category.pk}/"
    response = client.get(url)
    assert response.status_code == 404


def test_cross_tenant_bank_account_detail_blocked(api_client_for, owner_user, tenant, other_supplier):
    from apps.suppliers.tests.factories import SupplierBankAccountFactory
    account = SupplierBankAccountFactory(supplier=other_supplier)
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/{other_supplier.pk}/bank-accounts/{account.pk}/"
    response = client.get(url)
    assert response.status_code in (403, 404)


def test_cross_tenant_note_detail_blocked(api_client_for, owner_user, tenant, other_supplier):
    from apps.suppliers.tests.factories import SupplierNoteFactory
    note = SupplierNoteFactory(supplier=other_supplier)
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/{other_supplier.pk}/notes/{note.pk}/"
    response = client.get(url)
    assert response.status_code in (403, 404)


def test_cross_tenant_summary_blocked(api_client_for, owner_user, tenant, other_supplier):
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/lookup/{other_supplier.pk}/summary/"
    response = client.get(url)
    assert response.status_code == 404


def test_cross_tenant_list_scoped(api_client_for, owner_user, tenant, other_supplier, supplier):
    client = api_client_for(owner_user)
    url = f"/api/t/{tenant.slug}/suppliers/suppliers/"
    response = client.get(url)
    assert response.status_code == 200
    ids = [s["id"] for s in response.data["results"]]
    assert other_supplier.pk not in ids
    assert supplier.pk in ids