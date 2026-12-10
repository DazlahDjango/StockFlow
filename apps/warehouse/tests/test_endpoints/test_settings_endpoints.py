import pytest


pytestmark = pytest.mark.django_db


def test_get_settings(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.get(settings_url)
    assert response.status_code == 200
    body = response.json()["data"]
    assert body["allow_negative_stock"] is False
    assert body["require_location_on_movement"] is True


def test_update_settings(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.patch(settings_url, {"allow_negative_stock": True}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["allow_negative_stock"] is True


def test_update_settings_invalid_enum_returns_400(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.patch(settings_url, {"location_capacity_enforcement": "bogus"}, format="json")
    assert response.status_code == 400


def test_set_default_location(api_client_for, owner_user, location, settings_url):
    client = api_client_for(owner_user)
    response = client.patch(settings_url, {"default_receiving_location": str(location.pk)}, format="json")
    assert response.status_code == 200
    assert str(response.json()["data"]["default_receiving_location"]) == str(location.pk)


def test_set_default_location_other_warehouse_returns_404(api_client_for, owner_user, other_warehouse, settings_url, actor):
    from apps.warehouse.models import Location
    other_loc = Location.objects.create(
        tenant=other_warehouse.tenant,
        warehouse=other_warehouse,
        code="OTHER-LOC",
        slug="other-loc",
        name="Other Loc",
        path="OTHER-LOC",
        depth=0,
    )
    client = api_client_for(owner_user)
    response = client.patch(settings_url, {"default_receiving_location": str(other_loc.pk)}, format="json")
    assert response.status_code == 404


def test_reset_settings(api_client_for, owner_user, settings_url, warehouse):
    from apps.warehouse.models import WarehouseSettings
    settings_obj = WarehouseSettings.objects.for_warehouse(warehouse).first()
    settings_obj.allow_negative_stock = True
    settings_obj.save(update_fields=["allow_negative_stock"])
    client = api_client_for(owner_user)
    reset_url = f"{settings_url}reset/"
    response = client.post(reset_url)
    assert response.status_code == 200
    assert response.json()["data"]["allow_negative_stock"] is False