# apps/suppliers/tests/api/test_supplier_import_export_endpoints.py

import json

__all__ = [
    "test_export_csv_endpoint",
    "test_export_json_endpoint",
    "test_import_csv_endpoint",
    "test_import_json_endpoint",
]


def test_export_csv_endpoint(api_client_for, owner_user, io_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(f"{io_url}export/", {"format": "csv"}, format="json")
    assert response.status_code == 200
    assert response.data["format"] == "csv"


def test_export_json_endpoint(api_client_for, owner_user, io_url, supplier):
    client = api_client_for(owner_user)
    response = client.post(f"{io_url}export/", {"format": "json"}, format="json")
    assert response.status_code == 200
    assert response.data["format"] == "json"


def test_import_csv_endpoint(api_client_for, owner_user, io_url):
    client = api_client_for(owner_user)
    payload = {
        "format": "csv",
        "content": "name,code,slug\nImport API,IMP-API,import-api\n",
    }
    response = client.post(f"{io_url}import/", payload, format="json")
    assert response.status_code == 200
    assert len(response.data["created"]) >= 1


def test_import_json_endpoint(api_client_for, owner_user, io_url):
    client = api_client_for(owner_user)
    payload = {
        "format": "json",
        "content": json.dumps([{"name": "JSON API", "code": "JSON-API", "slug": "json-api"}]),
    }
    response = client.post(f"{io_url}import/", payload, format="json")
    assert response.status_code == 200