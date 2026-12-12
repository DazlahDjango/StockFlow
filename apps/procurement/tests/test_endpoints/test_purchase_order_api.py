import pytest
from decimal import Decimal

from apps.procurement.constants import PurchaseOrderStatus


pytestmark = pytest.mark.django_db


def _base_url(tenant):
    return f"/api/t/{tenant.slug}/procurement/orders/"


def _detail_url(tenant, order_id):
    return f"/api/t/{tenant.slug}/procurement/orders/{order_id}/"


def _line(product, quantity="10.0000", price="100.0000"):
    return {
        "product": str(product.pk),
        "product_sku": product.sku,
        "product_name": product.name,
        "unit_of_measure": "PCS",
        "quantity": str(Decimal(quantity)),
        "unit_price": str(Decimal(price)),
        "discount_percent": "0.00",
        "tax_percent": "0.00",
        "position": 1,
    }


def test_list_requires_auth(tenant):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(_base_url(tenant))
    assert response.status_code in (401, 403)


def test_list_returns_paginated(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.get(_base_url(tenant))
    assert response.status_code == 200


def test_list_scoped_to_tenant(api_client_for, tenant, other_tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.get(f"/api/t/{other_tenant.slug}/procurement/orders/")
    if response.status_code == 200:
        payload = response.json()
        rows = payload.get("results") or payload.get("data") or []
        assert len(rows) == 0


def test_create_success(api_client_for, tenant, owner_user, warehouse, supplier, product):
    client = api_client_for(owner_user)
    response = client.post(
        _base_url(tenant),
        data={"supplier": str(supplier.pk), "destination_warehouse": str(warehouse.pk), "currency": "KES", "lines": [_line(product)]},
        format="json",
    )
    assert response.status_code == 201
    payload = response.json()
    data = payload.get("data", payload)
    assert data["status"] == PurchaseOrderStatus.DRAFT


def test_create_requires_supplier(api_client_for, tenant, owner_user, warehouse, product):
    client = api_client_for(owner_user)
    response = client.post(
        _base_url(tenant),
        data={"destination_warehouse": str(warehouse.pk), "lines": [_line(product)]},
        format="json",
    )
    assert response.status_code == 400


def test_create_rejects_empty_lines(api_client_for, tenant, owner_user, supplier):
    client = api_client_for(owner_user)
    response = client.post(_base_url(tenant), data={"supplier": str(supplier.pk), "lines": []}, format="json")
    assert response.status_code in (400, 422)


def test_detail_success(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.get(_detail_url(tenant, purchase_order.pk))
    assert response.status_code == 200
    payload = response.json()
    data = payload.get("data", payload)
    assert data["id"] == str(purchase_order.pk)


def test_detail_cross_tenant_denied(api_client_for, tenant, other_tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.get(f"/api/t/{other_tenant.slug}/procurement/orders/{purchase_order.pk}/")
    assert response.status_code in (401, 403, 404)


def test_update_success(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.patch(_detail_url(tenant, purchase_order.pk), data={"notes": "patched note"}, format="json")
    assert response.status_code == 200
    purchase_order.refresh_from_db()
    assert purchase_order.notes == "patched note"


def test_delete_success(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.delete(_detail_url(tenant, purchase_order.pk))
    assert response.status_code == 200
    purchase_order.refresh_from_db()
    assert purchase_order.is_deleted is True


def test_submit_success(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, purchase_order.pk)}submit/")
    assert response.status_code == 200
    purchase_order.refresh_from_db()
    assert purchase_order.status == PurchaseOrderStatus.PENDING_APPROVAL


def test_approve_flow(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    client.post(f"{_detail_url(tenant, purchase_order.pk)}submit/")
    response = client.post(f"{_detail_url(tenant, purchase_order.pk)}approve/", data={"note": "ok"}, format="json")
    assert response.status_code == 200
    purchase_order.refresh_from_db()
    assert purchase_order.status == PurchaseOrderStatus.APPROVED


def test_approve_from_draft_fails(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, purchase_order.pk)}approve/", data={"note": "x"}, format="json")
    assert response.status_code in (400, 409, 422)


def test_reject_flow(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    client.post(f"{_detail_url(tenant, purchase_order.pk)}submit/")
    response = client.post(f"{_detail_url(tenant, purchase_order.pk)}reject/", data={"reason": "too costly"}, format="json")
    assert response.status_code == 200
    purchase_order.refresh_from_db()
    assert purchase_order.status == PurchaseOrderStatus.REJECTED


def test_reject_requires_reason(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    client.post(f"{_detail_url(tenant, purchase_order.pk)}submit/")
    response = client.post(f"{_detail_url(tenant, purchase_order.pk)}reject/", data={"reason": ""}, format="json")
    assert response.status_code in (400, 422)


def test_cancel_success(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, purchase_order.pk)}cancel/", data={"reason": "changed"}, format="json")
    assert response.status_code == 200
    purchase_order.refresh_from_db()
    assert purchase_order.status == PurchaseOrderStatus.CANCELLED


def test_close_requires_approved(api_client_for, tenant, owner_user, purchase_order):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, purchase_order.pk)}close/")
    assert response.status_code in (400, 403, 409, 422)