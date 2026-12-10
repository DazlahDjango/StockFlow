# apps/suppliers/tests/api/test_supplier_setting_endpoints.py

from apps.suppliers.constants import SupplierSettingKey

__all__ = [
    "test_list_settings",
    "test_retrieve_setting",
    "test_set_setting_value",
    "test_reset_setting_value",
    "test_bulk_set_settings",
    "test_reset_all_settings",
    "test_ensure_default_settings",
]


def test_list_settings(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.get(settings_url)
    assert response.status_code == 200


def test_retrieve_setting(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.get(f"{settings_url}{SupplierSettingKey.REQUIRE_CODE}/")
    assert response.status_code == 200


def test_set_setting_value(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.post(f"{settings_url}{SupplierSettingKey.REQUIRE_TAX_ID}/set/", {"value": True}, format="json")
    assert response.status_code == 200
    assert response.data["value"] is True


def test_reset_setting_value(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    client.post(f"{settings_url}{SupplierSettingKey.REQUIRE_TAX_ID}/set/", {"value": True}, format="json")
    response = client.post(f"{settings_url}{SupplierSettingKey.REQUIRE_TAX_ID}/reset/", format="json")
    assert response.status_code == 200


def test_bulk_set_settings(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.post(
        f"{settings_url}bulk-set/",
        {"entries": [{"key": SupplierSettingKey.REQUIRE_TAX_ID, "value": True}]},
        format="json",
    )
    assert response.status_code == 200


def test_reset_all_settings(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.post(f"{settings_url}reset-all/", format="json")
    assert response.status_code == 200


def test_ensure_default_settings(api_client_for, owner_user, settings_url):
    client = api_client_for(owner_user)
    response = client.post(f"{settings_url}ensure-defaults/", format="json")
    assert response.status_code == 200