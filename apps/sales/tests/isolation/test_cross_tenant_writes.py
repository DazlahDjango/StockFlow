# apps/sales/tests/isolation/test_cross_tenant_writes.py

from decimal import Decimal

import pytest

from apps.sales.exceptions import (
    OrderNotFound,
    SalesPermissionDenied,
    SalesValidationError,
)
from apps.sales.services.order.order_line_management import OrderLineManagementService


@pytest.mark.django_db
def test_actor_cannot_mutate_other_tenant_order(actor_a, order_b):
    payload = {"sku": "HACK", "quantity": "1", "unit_price": "1.00"}
    with pytest.raises(SalesPermissionDenied):
        OrderLineManagementService.add_line(actor=actor_a, order=order_b, payload=payload)


@pytest.mark.django_db
def test_actor_cannot_confirm_other_tenant_order(actor_a, order_b):
    from apps.sales.services.order.order_confirmation import OrderConfirmationService
    with pytest.raises(SalesPermissionDenied):
        OrderConfirmationService.confirm(actor=actor_a, order=order_b, skip_availability=True)


@pytest.mark.django_db
def test_actor_cannot_cancel_other_tenant_order(actor_a, order_b):
    from apps.sales.services.order.order_cancellation import OrderCancellationService
    with pytest.raises(SalesPermissionDenied):
        OrderCancellationService.cancel_direct(actor=actor_a, order=order_b, reason="customer_request")


@pytest.mark.django_db
def test_actor_cannot_release_other_tenant_reservation(actor_a, reservation_b):
    from apps.sales.services.reservation.reservation_release import ReservationReleaseService
    with pytest.raises(SalesPermissionDenied):
        ReservationReleaseService.release_reservation(actor=actor_a, reservation=reservation_b)


@pytest.mark.django_db
def test_actor_cannot_receive_other_tenant_return(actor_a, return_b):
    from apps.sales.exceptions import ReturnNotMutable
    from apps.sales.services import ReturnReceiptService
    with pytest.raises((SalesPermissionDenied, ReturnNotMutable)):
        ReturnReceiptService.receive(actor=actor_a, return_order=return_b)


@pytest.mark.django_db
def test_actor_cannot_update_other_tenant_customer(actor_a, customer_b):
    from apps.sales.services.customer.customer_management import CustomerManagementService
    with pytest.raises(SalesPermissionDenied):
        CustomerManagementService.update_customer(actor=actor_a, customer=customer_b, name="hacked", request=None)


@pytest.mark.django_db
def test_creating_order_in_tenant_a_does_not_land_in_tenant_b(actor_a, tenant_a, tenant_b):
    from apps.sales.models import SalesOrder
    from apps.sales.services.order.order_creation import OrderCreationService
    before_b = SalesOrder.objects.for_tenant(tenant_b).count()
    OrderCreationService.create_order(actor=actor_a, data={}, lines=[{"sku": "ISO-X", "quantity": "1", "unit_price": "10"}])
    assert SalesOrder.objects.for_tenant(tenant_b).count() == before_b
    assert SalesOrder.objects.for_tenant(tenant_a).filter(lines__sku="ISO-X").exists()