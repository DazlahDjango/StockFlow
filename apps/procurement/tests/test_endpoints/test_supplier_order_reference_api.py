import pytest

from apps.procurement.constants import SupplierOrderReferenceStatus


pytestmark = pytest.mark.django_db


def _base_url(tenant):
    return f"/api/t/{tenant.slug}/procurement/supplier-references/"


def _detail_url(tenant, reference_id):
    return f"/api/t/{tenant.slug}/procurement/supplier-references/{reference_id}/"


def test_list_requires_auth(tenant):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(_base_url(tenant))
    assert response.status_code in (401, 403)


def test_list_returns_paginated(api_client_for, tenant, owner_user, purchase_order):
    from apps.procurement.tests.factories import SupplierOrderReferenceFactory
    SupplierOrderReferenceFactory(tenant=tenant, purchase_order=purchase_order)
    client = api_client_for(owner_user)
    response = client.get(_base_url(tenant))
    assert response.status_code == 200


def test_create_success(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.post(
        _base_url(tenant),
        data={
            "purchase_order": str(purchase_order.pk),
            "supplier": str(purchase_order.supplier.pk),
            "reference": "SUP-REF-API-0001",
            "status": SupplierOrderReferenceStatus.ACTIVE,
        },
        format="json",
    )
    assert response.status_code == 201


def test_detail_success(api_client_for, tenant, owner_user, purchase_order):
    from apps.procurement.tests.factories import SupplierOrderReferenceFactory
    ref = SupplierOrderReferenceFactory(tenant=tenant, purchase_order=purchase_order)
    client = api_client_for(owner_user)
    response = client.get(_detail_url(tenant, ref.pk))
    assert response.status_code == 200


def test_update_success(api_client_for, tenant, owner_user, purchase_order):
    from apps.procurement.tests.factories import SupplierOrderReferenceFactory
    ref = SupplierOrderReferenceFactory(tenant=tenant, purchase_order=purchase_order)
    client = api_client_for(owner_user)
    response = client.patch(_detail_url(tenant, ref.pk), data={"status": SupplierOrderReferenceStatus.FULFILLED}, format="json")
    assert response.status_code == 200
    ref.refresh_from_db()
    assert ref.status == SupplierOrderReferenceStatus.FULFILLED


def test_delete_success(api_client_for, tenant, owner_user, purchase_order):
    from apps.procurement.tests.factories import SupplierOrderReferenceFactory
    ref = SupplierOrderReferenceFactory(tenant=tenant, purchase_order=purchase_order)
    client = api_client_for(owner_user)
    response = client.delete(_detail_url(tenant, ref.pk))
    assert response.status_code == 200
    ref.refresh_from_db()
    assert ref.is_deleted is True