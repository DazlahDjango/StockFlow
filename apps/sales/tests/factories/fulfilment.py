# apps/sales/tests/factories/fulfilment.py

import factory
from factory.django import DjangoModelFactory

from apps.sales.constants import FulfilmentStatus
from apps.sales.models import Fulfilment


class FulfilmentFactory(DjangoModelFactory):
    class Meta:
        model = Fulfilment

    tenant = factory.LazyAttribute(lambda o: o.order.tenant)
    fulfilment_number = factory.Sequence(lambda n: f"FL-{n:06d}")
    order = factory.SubFactory("apps.sales.tests.factories.sales_order.ReservedSalesOrderFactory")
    warehouse = factory.LazyAttribute(lambda o: o.order.warehouse)
    dispatch = None
    status = FulfilmentStatus.PENDING
    quantity_required = 10
    quantity_fulfilled = 0
    started_at = None
    picked_at = None
    packed_at = None
    dispatched_at = None
    completed_at = None
    assigned_to_id = None
    notes = ""
    metadata = factory.LazyFunction(dict)


class ReadyForDispatchFulfilmentFactory(FulfilmentFactory):
    status = FulfilmentStatus.READY_FOR_DISPATCH
    quantity_fulfilled = 10


class DispatchedFulfilmentFactory(FulfilmentFactory):
    status = FulfilmentStatus.DISPATCHED
    quantity_fulfilled = 10