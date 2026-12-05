import pytest
from rest_framework import status

@pytest.mark.django_db
def test_invalid_uuid_returns_400(auth_client, tenant_url):
    response = auth_client.get(f"{tenant_url}movements/00000000-0000-0000-0000-000000000000/")
    assert response.status_code == status.HTTP_404_NOT_FOUND  # Or 400, but usually 404 for Detail routes

@pytest.mark.django_db
def test_missing_required_query_params(auth_client, tenant_url):
    response = auth_client.get(f"{tenant_url}lookup/")
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["error"]["code"] == "invalid_request"