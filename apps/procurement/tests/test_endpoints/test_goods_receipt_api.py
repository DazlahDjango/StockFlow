import pytest
from decimal import Decimal

from apps.procurement.constants import GoodsReceiptStatus, PurchaseOrderStatus
from apps.procurement.services.purchase_order import approve_purchase_order, submit_purchase_order


pytestmark = pytest.mark.django_db


def _base_url(tenant):
    return f"/api/t/{tenant.slug}/procurement/receipts/"


def _detail_url(tenant, receipt_id):
    return f"/api/t/{tenant.slug}/procurement/receipts/{receipt_id}/"


def _approved_order(purchase_order, actor):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    return approve_purchase_order(actor=actor, purchase_order=purchase_order)


def _receipt_payload(purchase_order, quantity="5.0000"):
    line = purchase_order.lines.first()
    return {
        "purchase_order": str(purchase_order.pk),
        "warehouse": str(purchase_order.destination_warehouse.pk),
        "supplier": str(purchase_order.supplier.pk),
        "lines": [
            {
                "purchase_order_line": str(line.pk),
                "product": str(line.product_id) if line.product_id else None,
                "product_sku": line.product_sku,
                "product_name": line.product_name,
                "unit_of_measure": line.unit_of_measure,
                "quantity": str(Decimal(quantity)),
                "position": 1,
            }
        ],
    }


def test_list_requires_auth(tenant):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(_base_url(tenant))
    assert response.status_code in (401, 403)


def test_list_returns_paginated(api_client_for, tenant, owner_user, goods_receipt):
    client = api_client_for(owner_user)
    response = client.get(_base_url(tenant))
    assert response.status_code == 200


def test_create_requires_approved_order(api_client_for, tenant, owner_user, actor, purchase_order):
    client = api_client_for(owner_user)
    response = client.post(_base_url(tenant), data=_receipt_payload(purchase_order), format="json")
    assert response.status_code in (400, 403, 409, 422)


def test_create_success(api_client_for, tenant, owner_user, actor, purchase_order):
    _approved_order(purchase_order, actor)
    client = api_client_for(owner_user)
    response = client.post(_base_url(tenant), data=_receipt_payload(purchase_order), format="json")
    assert response.status_code == 201
    payload = response.json()
    data = payload.get("data", payload)
    assert data["status"] == GoodsReceiptStatus.DRAFT


def test_create_rejects_over_outstanding(api_client_for, tenant, owner_user, actor, purchase_order):
    _approved_order(purchase_order, actor)
    client = api_client_for(owner_user)
    response = client.post(_base_url(tenant), data=_receipt_payload(purchase_order, quantity="100.0000"), format="json")
    assert response.status_code in (400, 403, 422)


def test_detail_success(api_client_for, tenant, owner_user, goods_receipt):
    client = api_client_for(owner_user)
    response = client.get(_detail_url(tenant, goods_receipt.pk))
    assert response.status_code == 200


def test_update_success(api_client_for, tenant, owner_user, goods_receipt):
    client = api_client_for(owner_user)
    response = client.patch(_detail_url(tenant, goods_receipt.pk), data={"notes": "patched"}, format="json")
    assert response.status_code == 200
    goods_receipt.refresh_from_db()
    assert goods_receipt.notes == "patched"


def test_delete_success(api_client_for, tenant, owner_user, goods_receipt):
    client = api_client_for(owner_user)
    response = client.delete(_detail_url(tenant, goods_receipt.pk))
    assert response.status_code == 200
    goods_receipt.refresh_from_db()
    assert goods_receipt.is_deleted is True


def test_post_success(api_client_for, tenant, owner_user, actor, goods_receipt):
    _approved_order(goods_receipt.purchase_order, actor)
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, goods_receipt.pk)}post/")
    assert response.status_code == 200
    goods_receipt.refresh_from_db()
    assert goods_receipt.status == GoodsReceiptStatus.POSTED


def test_post_twice_fails(api_client_for, tenant, owner_user, actor, goods_receipt):
    _approved_order(goods_receipt.purchase_order, actor)
    client = api_client_for(owner_user)
    client.post(f"{_detail_url(tenant, goods_receipt.pk)}post/")
    response = client.post(f"{_detail_url(tenant, goods_receipt.pk)}post/")
    assert response.status_code in (400, 403, 409, 422)


def test_cancel_draft_success(api_client_for, tenant, owner_user, goods_receipt):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, goods_receipt.pk)}cancel/", data={"reason": "duplicate"}, format="json")
    assert response.status_code == 200
    goods_receipt.refresh_from_db()
    assert goods_receipt.status == GoodsReceiptStatus.CANCELLED


def test_cancel_posted_fails(api_client_for, tenant, owner_user, actor, goods_receipt):
    _approved_order(goods_receipt.purchase_order, actor)
    client = api_client_for(owner_user)
    client.post(f"{_detail_url(tenant, goods_receipt.pk)}post/")
    response = client.post(f"{_detail_url(tenant, goods_receipt.pk)}cancel/", data={"reason": "x"}, format="json")
    assert response.status_code in (400, 403, 409, 422)


def test_reverse_posted_success(api_client_for, tenant, owner_user, actor, goods_receipt):
    _approved_order(goods_receipt.purchase_order, actor)
    client = api_client_for(owner_user)
    client.post(f"{_detail_url(tenant, goods_receipt.pk)}post/")
    response = client.post(f"{_detail_url(tenant, goods_receipt.pk)}reverse/", data={"reason": "wrong"}, format="json")
    assert response.status_code == 200
    goods_receipt.refresh_from_db()
    assert goods_receipt.status == GoodsReceiptStatus.REVERSED


def test_reverse_draft_fails(api_client_for, tenant, owner_user, goods_receipt):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, goods_receipt.pk)}reverse/", data={"reason": "x"}, format="json")
    assert response.status_code in (400, 403, 409, 422)