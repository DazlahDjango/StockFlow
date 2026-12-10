# apps/suppliers/tests/api/test_supplier_note_endpoints.py

__all__ = [
    "test_list_notes",
    "test_create_note_endpoint",
    "test_retrieve_note",
    "test_update_note_endpoint",
    "test_partial_update_note",
    "test_delete_note_endpoint",
    "test_restore_note_endpoint",
    "test_pin_note_endpoint",
    "test_unpin_note_endpoint",
    "test_change_visibility_endpoint",
    "test_note_not_found",
]


def _payload(title="API Note", body="Body text"):
    return {"title": title, "body": body, "visibility": "internal"}


def test_list_notes(api_client_for, owner_user, notes_url, supplier_note):
    client = api_client_for(owner_user)
    response = client.get(notes_url)
    assert response.status_code == 200


def test_create_note_endpoint(api_client_for, owner_user, notes_url):
    client = api_client_for(owner_user)
    response = client.post(notes_url, _payload(), format="json")
    assert response.status_code == 201


def test_retrieve_note(api_client_for, owner_user, notes_url, supplier_note):
    client = api_client_for(owner_user)
    response = client.get(f"{notes_url}{supplier_note.pk}/")
    assert response.status_code == 200


def test_update_note_endpoint(api_client_for, owner_user, notes_url, supplier_note):
    client = api_client_for(owner_user)
    response = client.put(f"{notes_url}{supplier_note.pk}/", {"title": "Updated", "body": "Updated"}, format="json")
    assert response.status_code == 200


def test_partial_update_note(api_client_for, owner_user, notes_url, supplier_note):
    client = api_client_for(owner_user)
    response = client.patch(f"{notes_url}{supplier_note.pk}/", {"title": "Patched"}, format="json")
    assert response.status_code == 200


def test_delete_note_endpoint(api_client_for, owner_user, notes_url, supplier_note):
    client = api_client_for(owner_user)
    response = client.delete(f"{notes_url}{supplier_note.pk}/")
    assert response.status_code == 204


def test_restore_note_endpoint(api_client_for, owner_user, notes_url, supplier_note):
    supplier_note.soft_delete()
    client = api_client_for(owner_user)
    response = client.post(f"{notes_url}{supplier_note.pk}/restore/", format="json")
    assert response.status_code == 200


def test_pin_note_endpoint(api_client_for, owner_user, notes_url, supplier_note):
    client = api_client_for(owner_user)
    response = client.post(f"{notes_url}{supplier_note.pk}/pin/", format="json")
    assert response.status_code == 200
    assert response.data["is_pinned"] is True


def test_unpin_note_endpoint(api_client_for, owner_user, notes_url, supplier_note):
    supplier_note.is_pinned = True
    supplier_note.save()
    client = api_client_for(owner_user)
    response = client.post(f"{notes_url}{supplier_note.pk}/unpin/", format="json")
    assert response.status_code == 200
    assert response.data["is_pinned"] is False


def test_change_visibility_endpoint(api_client_for, owner_user, notes_url, supplier_note):
    client = api_client_for(owner_user)
    response = client.post(f"{notes_url}{supplier_note.pk}/visibility/", {"visibility": "finance"}, format="json")
    assert response.status_code == 200
    assert response.data["visibility"] == "finance"


def test_note_not_found(api_client_for, owner_user, notes_url):
    client = api_client_for(owner_user)
    response = client.get(f"{notes_url}999999999/")
    assert response.status_code == 404