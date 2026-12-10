# apps/sales/tests/api/test_return_order_views.py

import pytest


@pytest.mark.django_db
def test_list_returns(api_client, url, return_order):
    resp = api_client.get(f"{url}/returns/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_retrieve_return(api_client, url, return_order):
    resp = api_client.get(f"{url}/returns/{return_order.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_create_return_requires_lines(api_client, url, order_with_lines):
    payload = {"order_id": str(order_with_lines.pk), "reason": "damaged", "lines": []}
    resp = api_client.post(f"{url}/returns/", payload, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_approve_return(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/approve/", {}, format="json")
    assert resp.status_code in (200, 409)


@pytest.mark.django_db
def test_reject_return_requires_reason(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/reject/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_receive_return_requires_approved(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/receive/", {}, format="json")
    assert resp.status_code == 409


@pytest.mark.django_db
def test_record_line_received_requires_line_id(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/line-received/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_complete_inspection_requires_received(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/complete-inspection/", {}, format="json")
    assert resp.status_code == 409


@pytest.mark.django_db
def test_set_line_disposition_requires_line_id(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/line-disposition/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_restock_requires_received(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/restock/", {}, format="json")
    assert resp.status_code == 409


@pytest.mark.django_db
def test_write_off_requires_received(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/write-off/", {}, format="json")
    assert resp.status_code == 409


@pytest.mark.django_db
def test_cancel_requires_reason(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/cancel/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_reverse_requires_reason(api_client, url, return_order):
    resp = api_client.post(f"{url}/returns/{return_order.pk}/reverse/", {}, format="json")
    assert resp.status_code in (400, 409)