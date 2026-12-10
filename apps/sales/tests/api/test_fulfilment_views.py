# apps/sales/tests/api/test_fulfilment_views.py

import pytest


@pytest.mark.django_db
def test_list_fulfilments(api_client, url, fulfilment):
    resp = api_client.get(f"{url}/fulfilments/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_retrieve_fulfilment(api_client, url, fulfilment):
    resp = api_client.get(f"{url}/fulfilments/{fulfilment.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_create_fulfilment(api_client, url, order_with_lines):
    payload = {"order_id": str(order_with_lines.pk)}
    resp = api_client.post(f"{url}/fulfilments/", payload, format="json")
    assert resp.status_code in (201, 409)


@pytest.mark.django_db
def test_start_picking(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/pick/start/", {}, format="json")
    assert resp.status_code in (200, 409)


@pytest.mark.django_db
def test_record_pick_requires_quantity(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/pick/record/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_complete_picking_requires_picked(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/pick/complete/", {}, format="json")
    assert resp.status_code in (400, 409)


@pytest.mark.django_db
def test_cancel_picking_requires_reason(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/pick/cancel/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_start_packing(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/pack/start/", {}, format="json")
    assert resp.status_code in (200, 409)


@pytest.mark.django_db
def test_record_pack_requires_quantity(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/pack/record/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_cancel_fulfilment_requires_reason(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/cancel/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_fail_fulfilment_requires_reason(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/fail/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_reverse_requires_reason(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/reverse/", {}, format="json")
    assert resp.status_code in (400, 409)


@pytest.mark.django_db
def test_reopen_requires_terminal_state(api_client, url, fulfilment):
    resp = api_client.post(f"{url}/fulfilments/{fulfilment.pk}/reopen/", {}, format="json")
    assert resp.status_code == 409