import pytest
from decimal import Decimal

from apps.inventory.constants import ReservationStatus
from apps.inventory.exceptions import InsufficientAvailableStockError, ReservationExistsError
from apps.inventory.services.availability import AvailabilityService, ReservationService
from apps.inventory.tests.factories import StockBalanceFactory, StockReservationFactory

@pytest.mark.django_db
def test_availability_math(tenant, product, warehouse):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"), quantity_reserved=Decimal("3.00"))
    snap = AvailabilityService.snapshot(tenant=tenant, product=product, warehouse=warehouse)
    assert snap.on_hand == Decimal("10.00")
    assert snap.reserved == Decimal("3.00")
    assert snap.available == Decimal("7.00")

@pytest.mark.django_db
def test_create_reservation_success(tenant, product, warehouse, actor):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"), quantity_reserved=Decimal("0.00"))
    
    res = ReservationService.create_reservation(
        tenant=tenant, product=product, warehouse=warehouse,
        quantity=Decimal("4.00"), reference_type="sales_order",
        reference_id="SO-123", actor=actor
    )
    assert res.status == ReservationStatus.ACTIVE
    snap = AvailabilityService.snapshot(tenant=tenant, product=product, warehouse=warehouse)
    assert snap.available == Decimal("6.00")

@pytest.mark.django_db
def test_create_reservation_insufficient(tenant, product, warehouse, actor):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("2.00"), quantity_reserved=Decimal("0.00"))
    with pytest.raises(InsufficientAvailableStockError):
        ReservationService.create_reservation(
            tenant=tenant, product=product, warehouse=warehouse,
            quantity=Decimal("5.00"), reference_type="sales_order",
            reference_id="SO-124", actor=actor
        )

@pytest.mark.django_db
def test_release_reservation(tenant, product, warehouse, actor, reservation):
    # reservation fixture creates qty=2
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"), quantity_reserved=Decimal("2.00"))
    
    ReservationService.release_reservation(reservation=reservation, actor=actor)
    
    snap = AvailabilityService.snapshot(tenant=tenant, product=product, warehouse=warehouse)
    assert snap.reserved == Decimal("0.00")
    assert snap.available == Decimal("10.00")