# apps/sales/tests/factories/dispatch.py

import factory
from factory.django import DjangoModelFactory

from apps.sales.constants import DispatchStatus
from apps.sales.models import Dispatch


class DispatchFactory(DjangoModelFactory):
    class Meta:
        model = Dispatch

    tenant = factory.LazyAttribute(lambda o: o.order.tenant)
    dispatch_number = factory.Sequence(lambda n: f"DS-{n:06d}")
    order = factory.SubFactory("apps.sales.tests.factories.sales_order.ReservedSalesOrderFactory")
    fulfilment = None
    customer = factory.LazyAttribute(lambda o: o.order.customer)
    warehouse = factory.LazyAttribute(lambda o: o.order.warehouse)
    status = DispatchStatus.DRAFT
    carrier = "Test Carrier"
    tracking_number = ""
    shipping_method = "standard"
    quantity_dispatched = 10
    dispatched_at = None
    expected_delivery_at = None
    delivered_at = None
    failed_at = None
    returned_at = None
    cancelled_at = None
    shipped_from = factory.LazyFunction(dict)
    shipped_to = factory.LazyFunction(dict)
    notes = ""
    metadata = factory.LazyFunction(dict)


class InTransitDispatchFactory(DispatchFactory):
    status = DispatchStatus.IN_TRANSIT


class DeliveredDispatchFactory(DispatchFactory):
    status = DispatchStatus.DELIVERED