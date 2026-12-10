# apps/sales/tests/api/test_sales_note_views.py

import pytest


@pytest.mark.django_db
def test_list_notes(api_client, url):
    resp = api_client.get(f"{url}/notes/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_create_note_requires_target(api_client, url):
    resp = api_client.post(f"{url}/notes/", {"body": "hello"}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_create_note_for_order(api_client, url, order):
    payload = {"order_id": str(order.pk), "body": "a note", "note_type": "internal", "visibility": "team"}
    resp = api_client.post(f"{url}/notes/", payload, format="json")
    assert resp.status_code == 201
    assert resp.data["body"] == "a note"


@pytest.mark.django_db
def test_update_note(api_client, url, order):
    payload = {"order_id": str(order.pk), "body": "first"}
    create = api_client.post(f"{url}/notes/", payload, format="json")
    note_id = create.data["id"]
    resp = api_client.patch(f"{url}/notes/{note_id}/", {"body": "updated"}, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_pin_note(api_client, url, order):
    payload = {"order_id": str(order.pk), "body": "pinned"}
    create = api_client.post(f"{url}/notes/", payload, format="json")
    note_id = create.data["id"]
    resp = api_client.post(f"{url}/notes/{note_id}/pin/", {}, format="json")
    assert resp.status_code == 200
    assert resp.data["pinned"] is True


@pytest.mark.django_db
def test_unpin_note(api_client, url, order):
    payload = {"order_id": str(order.pk), "body": "pinned", "pinned": True}
    create = api_client.post(f"{url}/notes/", payload, format="json")
    note_id = create.data["id"]
    resp = api_client.post(f"{url}/notes/{note_id}/unpin/", {}, format="json")
    assert resp.status_code == 200
    assert resp.data["pinned"] is False


@pytest.mark.django_db
def test_delete_note(api_client, url, order):
    payload = {"order_id": str(order.pk), "body": "delete me"}
    create = api_client.post(f"{url}/notes/", payload, format="json")
    note_id = create.data["id"]
    resp = api_client.delete(f"{url}/notes/{note_id}/")
    assert resp.status_code == 204