# apps/sales/tests/isolation/test_ignored_tenant_headers.py

import pytest


@pytest.mark.django_db
def test_ignored_tenant_header_does_not_override_context(api_client_a, url_a, tenant_a, tenant_b, order_a):
    response = api_client_a.get(f"{url_a}/orders/{order_a.pk}/", HTTP_X_TENANT_ID=str(tenant_b.pk))
    assert response.status_code == 200
    assert str(response.data["tenant_id"]) == str(tenant_a.pk)


@pytest.mark.django_db
def test_ignored_tenant_header_does_not_bypass_scope(api_client_a, url_a, tenant_b, order_b):
    response = api_client_a.get(f"{url_a}/orders/{order_b.pk}/", HTTP_X_TENANT_ID=str(tenant_b.pk))
    assert response.status_code == 404


@pytest.mark.django_db
def test_tenant_field_in_body_is_ignored_on_create(api_client_a, url_a, tenant_a, tenant_b):
    payload = {
        "tenant": str(tenant_b.pk),
        "tenant_id": str(tenant_b.pk),
        "currency": "USD",
        "lines": [{"sku": "ISO-HDR", "quantity": "1", "unit_price": "10.00"}],
    }
    response = api_client_a.post(f"{url_a}/orders/", payload, format="json")
    assert response.status_code in (201, 400)
    if response.status_code == 201:
        from apps.sales.models import SalesOrder
        created = SalesOrder.all_objects.get(pk=response.data["id"])
        assert str(created.tenant_id) == str(tenant_a.pk)
        assert str(created.tenant_id) != str(tenant_b.pk)


@pytest.mark.django_db
def test_tenant_field_in_body_ignored_on_update(api_client_a, url_a, order_a, tenant_a, tenant_b):
    response = api_client_a.patch(
        f"{url_a}/orders/{order_a.pk}/",
        {"tenant": str(tenant_b.pk), "notes": "iso-check"},
        format="json",
    )
    assert response.status_code in (200, 400)
    order_a.refresh_from_db()
    assert str(order_a.tenant_id) == str(tenant_a.pk)