import pytest
from decimal import Decimal
from rest_framework import status
from apps.inventory.constants import ReservationStatus
from apps.inventory.tests.factories import StockBalanceFactory, StockReservationFactory

@pytest.mark.django_db
def test_create_reservation(auth_client, tenant_url, tenant, product, warehouse):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"))
    
    data = {
        "product": str(product.pk),
        "warehouse": str(warehouse.pk),
        "quantity": "2.00",
        "reference_type": "sales_order",
        "reference_id": "SO-1234"
    }
    response = auth_client.post(f"{tenant_url}reservations/", data)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["data"]["status"] == ReservationStatus.ACTIVE

@pytest.mark.django_db
def test_release_reservation_action(auth_client, tenant_url, tenant, product, warehouse):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"), quantity_reserved=Decimal("2.00"))
    reservation = StockReservationFactory(tenant=tenant, product=product, warehouse=warehouse, quantity=Decimal("2.00"), status=ReservationStatus.ACTIVE)
    
    response = auth_client.post(f"{tenant_url}reservations/{reservation.pk}/release/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == ReservationStatus.RELEASED

@pytest.mark.django_db
def test_expire_reservation_action(auth_client, tenant_url, tenant, product, warehouse):
    from django.utils import timezone
    from datetime import timedelta
    
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"), quantity_reserved=Decimal("2.00"))
    reservation = StockReservationFactory(
        tenant=tenant, product=product, warehouse=warehouse, 
        quantity=Decimal("2.00"), status=ReservationStatus.ACTIVE,
        expires_at=timezone.now() - timedelta(hours=1) # Already expired
    )
    
    response = auth_client.post(f"{tenant_url}reservations/{reservation.pk}/expire/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == ReservationStatus.EXPIRED