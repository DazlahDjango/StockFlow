# apps/sales/tests/factories/reservation.py

import factory
from django.utils import timezone
from factory.django import DjangoModelFactory

from apps.sales.constants import ReservationStatus
from apps.sales.models import Reservation


class ReservationFactory(DjangoModelFactory):
    class Meta:
        model = Reservation

    tenant = factory.LazyAttribute(lambda o: o.order.tenant)
    order = factory.SubFactory("apps.sales.tests.factories.sales_order.ConfirmedSalesOrderFactory")
    line = factory.SubFactory(
        "apps.sales.tests.factories.sales_order_line.SalesOrderLineFactory",
        order=factory.SelfAttribute("..order"),
    )
    product_id = None
    product_variant_id = None
    warehouse = factory.LazyAttribute(lambda o: o.order.warehouse)
    stock_reservation_id = None
    reference = ""
    status = ReservationStatus.ACTIVE
    quantity_reserved = 10
    quantity_consumed = 0
    quantity_released = 0
    expires_at = factory.LazyFunction(lambda: timezone.now() + timezone.timedelta(hours=24))
    released_at = None
    consumed_at = None
    release_reason = ""
    notes = ""
    metadata = factory.LazyFunction(dict)


class ExpiredReservationFactory(ReservationFactory):
    status = ReservationStatus.EXPIRED
    expires_at = factory.LazyFunction(lambda: timezone.now() - timezone.timedelta(hours=1))


class ReleasedReservationFactory(ReservationFactory):
    status = ReservationStatus.RELEASED
    quantity_released = 10
    released_at = factory.LazyFunction(timezone.now)