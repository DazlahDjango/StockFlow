# apps/sales/tests/factories/return_order.py

import factory
from factory.django import DjangoModelFactory

from apps.sales.constants import ReturnReason, ReturnStatus
from apps.sales.models import ReturnOrder


class ReturnOrderFactory(DjangoModelFactory):
    class Meta:
        model = ReturnOrder

    tenant = factory.LazyAttribute(lambda o: o.order.tenant)
    return_number = factory.Sequence(lambda n: f"RT-{n:06d}")
    order = factory.SubFactory("apps.sales.tests.factories.sales_order.DispatchedSalesOrderFactory")
    dispatch = None
    customer = factory.LazyAttribute(lambda o: o.order.customer)
    warehouse = factory.LazyAttribute(lambda o: o.order.warehouse)
    status = ReturnStatus.REQUESTED
    reason = ReturnReason.DAMAGED
    reason_details = ""
    requested_at = None
    requested_by_id = None
    approved_at = None
    approved_by_id = None
    rejected_at = None
    rejected_by_id = None
    rejection_reason = ""
    received_at = None
    completed_at = None
    quantity_returned = 0
    quantity_restocked = 0
    quantity_written_off = 0
    refund_amount = 0
    restock_fee = 0
    currency = "KES"
    notes = ""
    internal_notes = ""
    metadata = factory.LazyFunction(dict)


class ApprovedReturnOrderFactory(ReturnOrderFactory):
    status = ReturnStatus.APPROVED


class ReceivedReturnOrderFactory(ReturnOrderFactory):
    status = ReturnStatus.RECEIVED