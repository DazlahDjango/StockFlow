import pytest
from rest_framework import status
from apps.inventory.tests.factories import StockMovementReasonFactory

@pytest.mark.django_db
def test_list_reasons(auth_client, tenant_url, tenant):
    StockMovementReasonFactory(tenant=tenant, code="TEST1")
    response = auth_client.get(f"{tenant_url}reasons/")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) >= 1

@pytest.mark.django_db
def test_create_reason(auth_client, tenant_url):
    data = {
        "code": "DAMAGE",
        "label": "Damaged Goods",
        "movement_type": "adjustment_out",
        "is_active": True
    }
    response = auth_client.post(f"{tenant_url}reasons/", data)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["data"]["code"] == "DAMAGE"

@pytest.mark.django_db
def test_update_reason(auth_client, tenant_url, tenant):
    reason = StockMovementReasonFactory(tenant=tenant, label="Old Label")
    response = auth_client.patch(f"{tenant_url}reasons/{reason.pk}/", {"label": "New Label"})
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["label"] == "New Label"

@pytest.mark.django_db
def test_destroy_reason_soft_deletes(auth_client, tenant_url, tenant):
    reason = StockMovementReasonFactory(tenant=tenant)
    response = auth_client.delete(f"{tenant_url}reasons/{reason.pk}/")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    reason.refresh_from_db()
    assert reason.is_deleted is True
    assert reason.deleted_by is not None

@pytest.mark.django_db
def test_activate_deactivate_reason(auth_client, tenant_url, tenant):
    reason = StockMovementReasonFactory(tenant=tenant, is_active=True)
    
    # Deactivate
    res1 = auth_client.post(f"{tenant_url}reasons/{reason.pk}/deactivate/")
    assert res1.status_code == status.HTTP_200_OK
    assert res1.data["data"]["is_active"] is False
    
    # Activate
    res2 = auth_client.post(f"{tenant_url}reasons/{reason.pk}/activate/")
    assert res2.status_code == status.HTTP_200_OK
    assert res2.data["data"]["is_active"] is True