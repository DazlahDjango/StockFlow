# apps/sales/tests/isolation/test_url_manipulation.py

import pytest


@pytest.mark.django_db
def test_cross_tenant_order_id_returns_404(api_client_a, url_a, order_b):
    response = api_client_a.get(f"{url_a}/orders/{order_b.pk}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_cross_tenant_customer_id_returns_404(api_client_a, url_a, customer_b):
    response = api_client_a.get(f"{url_a}/customers/{customer_b.pk}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_cross_tenant_reservation_id_returns_404(api_client_a, url_a, reservation_b):
    response = api_client_a.get(f"{url_a}/reservations/{reservation_b.pk}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_cross_tenant_dispatch_id_returns_404(api_client_a, url_a, dispatch_b):
    response = api_client_a.get(f"{url_a}/dispatches/{dispatch_b.pk}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_cross_tenant_return_id_returns_404(api_client_a, url_a, return_b):
    response = api_client_a.get(f"{url_a}/returns/{return_b.pk}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_using_wrong_tenant_slug_in_url_still_requires_membership(api_client_b, tenant_a, order_a):
    response = api_client_b.get(f"/api/t/{tenant_a.slug}/sales/orders/{order_a.pk}/")
    assert response.status_code in (401, 403, 404)