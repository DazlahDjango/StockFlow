# apps/sales/tests/isolation/test_cross_tenant_reads.py

import pytest

from apps.sales.selectors.customer import CustomerSelector
from apps.sales.selectors.dispatch import DispatchSelector
from apps.sales.selectors.fulfilment import FulfilmentSelector
from apps.sales.selectors.reservation import ReservationSelector
from apps.sales.selectors.return_order import ReturnOrderSelector
from apps.sales.selectors.sales_order import SalesOrderSelector


@pytest.mark.django_db
def test_actor_cannot_read_other_tenant_order(actor_a, order_b):
    from apps.sales.exceptions import OrderNotFound
    with pytest.raises(OrderNotFound):
        SalesOrderSelector.get_order(actor=actor_a, order_id=order_b.pk)


@pytest.mark.django_db
def test_actor_cannot_read_other_tenant_reservation(actor_a, reservation_b):
    from apps.sales.exceptions import ReservationNotFound
    with pytest.raises(ReservationNotFound):
        ReservationSelector.get_reservation(actor=actor_a, reservation_id=reservation_b.pk)


@pytest.mark.django_db
def test_actor_cannot_read_other_tenant_fulfilment(actor_a, fulfilment_b):
    from apps.sales.exceptions import FulfilmentNotFound
    with pytest.raises(FulfilmentNotFound):
        FulfilmentSelector.get_fulfilment(actor=actor_a, fulfilment_id=fulfilment_b.pk)


@pytest.mark.django_db
def test_actor_cannot_read_other_tenant_dispatch(actor_a, dispatch_b):
    from apps.sales.exceptions import DispatchNotFound
    with pytest.raises(DispatchNotFound):
        DispatchSelector.get_dispatch(actor=actor_a, dispatch_id=dispatch_b.pk)


@pytest.mark.django_db
def test_actor_cannot_read_other_tenant_return(actor_a, return_b):
    from apps.sales.exceptions import ReturnNotFound
    with pytest.raises(ReturnNotFound):
        ReturnOrderSelector.get_return(actor=actor_a, return_id=return_b.pk)


@pytest.mark.django_db
def test_actor_cannot_read_other_tenant_customer(actor_a, customer_b):
    from apps.sales.exceptions import CustomerNotFound
    with pytest.raises(CustomerNotFound):
        CustomerSelector.get_customer(actor=actor_a, customer_id=customer_b.pk)


@pytest.mark.django_db
def test_actor_can_read_own_tenant(actor_a, order_a, customer_a):
    assert SalesOrderSelector.get_order(actor=actor_a, order_id=order_a.pk).pk == order_a.pk
    assert CustomerSelector.get_customer(actor=actor_a, customer_id=customer_a.pk).pk == customer_a.pk