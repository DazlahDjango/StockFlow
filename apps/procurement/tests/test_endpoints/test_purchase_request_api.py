import pytest
from decimal import Decimal

from apps.procurement.constants import PurchaseRequestStatus
from apps.procurement.models import PurchaseRequest


pytestmark = pytest.mark.django_db


def _base_url(tenant):
    return f"/api/t/{tenant.slug}/procurement/requests/"


def _detail_url(tenant, request_id):
    return f"/api/t/{tenant.slug}/procurement/requests/{request_id}/"


def _line(product, quantity="5.0000", price="100.0000"):
    return {
        "product": str(product.pk),
        "product_sku": product.sku,
        "product_name": product.name,
        "unit_of_measure": "PCS",
        "quantity": str(Decimal(quantity)),
        "estimated_unit_price": str(Decimal(price)),
        "position": 1,
    }


def test_list_requires_auth(tenant):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(_base_url(tenant))
    assert response.status_code in (401, 403)


def test_list_returns_paginated(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.get(_base_url(tenant))
    assert response.status_code == 200
    payload = response.json()
    assert "results" in payload or "data" in payload


def test_list_scoped_to_tenant(api_client_for, tenant, other_tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.get(f"/api/t/{other_tenant.slug}/procurement/requests/")
    if response.status_code == 200:
        payload = response.json()
        rows = payload.get("results") or payload.get("data") or []
        assert len(rows) == 0


def test_create_success(api_client_for, tenant, owner_user, warehouse, supplier, product):
    client = api_client_for(owner_user)
    response = client.post(
        _base_url(tenant),
        data={"title": "API Created Request", "warehouse": str(warehouse.pk), "preferred_supplier": str(supplier.pk), "currency": "KES", "lines": [_line(product)]},
        format="json",
    )
    assert response.status_code == 201
    payload = response.json()
    data = payload.get("data", payload)
    assert data["title"] == "API Created Request"
    assert data["status"] == PurchaseRequestStatus.DRAFT


def test_create_rejects_empty_lines(api_client_for, tenant, owner_user, warehouse):
    client = api_client_for(owner_user)
    response = client.post(
        _base_url(tenant),
        data={"title": "No Lines", "warehouse": str(warehouse.pk), "lines": []},
        format="json",
    )
    assert response.status_code in (400, 422)


def test_detail_success(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.get(_detail_url(tenant, purchase_request.pk))
    assert response.status_code == 200
    payload = response.json()
    data = payload.get("data", payload)
    assert data["id"] == str(purchase_request.pk)


def test_detail_cross_tenant_denied(api_client_for, tenant, other_tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.get(f"/api/t/{other_tenant.slug}/procurement/requests/{purchase_request.pk}/")
    assert response.status_code in (401, 403, 404)


def test_update_success(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.patch(_detail_url(tenant, purchase_request.pk), data={"title": "Patched Title"}, format="json")
    assert response.status_code == 200
    purchase_request.refresh_from_db()
    assert purchase_request.title == "Patched Title"


def test_update_non_draft_fails(api_client_for, tenant, owner_user, purchase_request):
    purchase_request.mark_submitted(by=None)
    purchase_request.save()
    client = api_client_for(owner_user)
    response = client.patch(_detail_url(tenant, purchase_request.pk), data={"title": "X"}, format="json")
    assert response.status_code in (400, 403, 409, 422)


def test_delete_success(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.delete(_detail_url(tenant, purchase_request.pk))
    assert response.status_code == 200
    purchase_request.refresh_from_db()
    assert purchase_request.is_deleted is True


def test_submit_success(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, purchase_request.pk)}submit/")
    assert response.status_code == 200
    purchase_request.refresh_from_db()
    assert purchase_request.status == PurchaseRequestStatus.SUBMITTED


def test_submit_twice_fails(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    client.post(f"{_detail_url(tenant, purchase_request.pk)}submit/")
    response = client.post(f"{_detail_url(tenant, purchase_request.pk)}submit/")
    assert response.status_code in (400, 403, 409, 422)


def test_cancel_success(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, purchase_request.pk)}cancel/", data={"reason": "changed plan"}, format="json")
    assert response.status_code == 200
    purchase_request.refresh_from_db()
    assert purchase_request.status == PurchaseRequestStatus.CANCELLED


def test_cancel_requires_reason(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, purchase_request.pk)}cancel/", data={"reason": ""}, format="json")
    assert response.status_code in (400, 422)


def test_convert_requires_approved(api_client_for, tenant, owner_user, purchase_request):
    client = api_client_for(owner_user)
    response = client.post(f"{_detail_url(tenant, purchase_request.pk)}convert/", data={}, format="json")
    assert response.status_code in (400, 403, 409, 422)