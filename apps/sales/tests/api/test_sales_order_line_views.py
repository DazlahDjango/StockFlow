# apps/sales/tests/api/test_sales_order_line_views.py

import pytest


@pytest.mark.django_db
def test_list_lines_requires_order_id(api_client, url):
    resp = api_client.get(f"{url}/order-lines/")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_list_lines_for_order(api_client, url, order_with_lines):
    resp = api_client.get(f"{url}/order-lines/?order_id={order_with_lines.pk}")
    assert resp.status_code == 200
    assert resp.data["count"] == 2


@pytest.mark.django_db
def test_retrieve_line(api_client, url, order_with_lines):
    line = order_with_lines.lines.active().first()
    resp = api_client.get(f"{url}/order-lines/{line.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_create_line(api_client, url, order):
    payload = {"order_id": str(order.pk), "sku": "API-NEW-LINE", "quantity": "2", "unit_price": "10.00"}
    resp = api_client.post(f"{url}/order-lines/", payload, format="json")
    assert resp.status_code == 201
    assert resp.data["sku"] == "API-NEW-LINE"


@pytest.mark.django_db
def test_create_line_without_order_id(api_client, url):
    resp = api_client.post(f"{url}/order-lines/", {"sku": "X", "quantity": "1", "unit_price": "1"}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_update_line(api_client, url, order_with_lines):
    line = order_with_lines.lines.active().first()
    resp = api_client.patch(f"{url}/order-lines/{line.pk}/", {"quantity": "5"}, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_delete_line(api_client, url, order_with_lines):
    line = order_with_lines.lines.active().first()
    resp = api_client.delete(f"{url}/order-lines/{line.pk}/")
    assert resp.status_code == 204


@pytest.mark.django_db
def test_reorder_lines(api_client, url, order_with_lines):
    line_ids = list(order_with_lines.lines.active().values_list("pk", flat=True))
    payload = {"order_id": str(order_with_lines.pk), "line_ids": [str(x) for x in line_ids]}
    resp = api_client.post(f"{url}/order-lines/reorder/", payload, format="json")
    assert resp.status_code == 200