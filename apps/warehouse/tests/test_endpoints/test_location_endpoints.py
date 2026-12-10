import pytest


pytestmark = pytest.mark.django_db


def test_list_locations_empty(api_client_for, owner_user, location_url):
    client = api_client_for(owner_user)
    response = client.get(location_url)
    assert response.status_code == 200
    assert response.json()["meta"]["count"] == 0


def test_create_root_location(api_client_for, owner_user, location_url):
    client = api_client_for(owner_user)
    response = client.post(location_url, {"name": "Root", "code": "ROOT-1"}, format="json")
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["code"] == "ROOT-1"
    assert body["depth"] == 0
    assert body["path"] == "ROOT-1"


def test_create_child_location(api_client_for, owner_user, location, location_url):
    client = api_client_for(owner_user)
    response = client.post(location_url, {"name": "Child", "code": "CHILD-1", "parent": str(location.pk)}, format="json")
    assert response.status_code == 201
    body = response.json()["data"]
    assert str(body["parent_id"]) == str(location.pk)
    assert body["depth"] == 1
    assert body["path"] == f"{location.path}/CHILD-1"


def test_move_location(api_client_for, owner_user, location, child_location, location_url):
    from apps.warehouse.models import Location
    new_parent = Location.objects.create(
        tenant=location.tenant,
        warehouse=location.warehouse,
        code="NEWPARENT",
        slug="newparent",
        name="New Parent",
        path="NEWPARENT",
        depth=0,
    )
    client = api_client_for(owner_user)
    response = client.post(f"{location_url}{child_location.pk}/move/", {"parent": str(new_parent.pk)}, format="json")
    assert response.status_code == 200
    body = response.json()["data"]
    assert str(body["parent_id"]) == str(new_parent.pk)
    assert body["path"] == f"NEWPARENT/{child_location.code}"


def test_move_self_returns_422(api_client_for, owner_user, location, location_url):
    client = api_client_for(owner_user)
    response = client.post(f"{location_url}{location.pk}/move/", {"parent": str(location.pk)}, format="json")
    assert response.status_code == 422


def test_move_under_descendant_returns_422(api_client_for, owner_user, location, child_location, location_url):
    client = api_client_for(owner_user)
    response = client.post(f"{location_url}{location.pk}/move/", {"parent": str(child_location.pk)}, format="json")
    assert response.status_code == 422


def test_archive_location_with_children_returns_400(api_client_for, owner_user, location, child_location, location_url):
    client = api_client_for(owner_user)
    response = client.post(f"{location_url}{location.pk}/archive/")
    assert response.status_code == 400


def test_tree_endpoint(api_client_for, owner_user, location, child_location, location_url):
    client = api_client_for(owner_user)
    response = client.get(f"{location_url}tree/")
    assert response.status_code == 200
    body = response.json()["data"]
    assert len(body) == 2
    assert any(str(item["id"]) == str(location.pk) for item in body)


def test_defaults_endpoint(api_client_for, owner_user, location, location_url):
    client = api_client_for(owner_user)
    response = client.get(f"{location_url}defaults/")
    assert response.status_code == 200
    body = response.json()["data"]
    assert "receiving" in body
    assert "dispatch" in body