# apps/sales/tests/factories/sales_order.py

import factory
from factory.django import DjangoModelFactory

from apps.sales.constants import (
    ApprovalStatus,
    DiscountType,
    PaymentTerms,
    ReservationPolicy,
    SalesOrderPriority,
    SalesOrderSource,
    SalesOrderStatus,
    ShippingMethod,
    TaxMode,
)
from apps.sales.models import SalesOrder


class SalesOrderFactory(DjangoModelFactory):
    class Meta:
        model = SalesOrder

    tenant = factory.SubFactory("apps.sales.tests.factories.sales_policy.TenantFactory")
    order_number = factory.Sequence(lambda n: f"SO-{n:06d}")
    external_reference = ""
    customer = factory.SubFactory("apps.sales.tests.factories.customer.CustomerFactory", tenant=factory.SelfAttribute("..tenant"))
    customer_name = factory.LazyAttribute(lambda o: o.customer.name if o.customer else "")
    customer_email = factory.LazyAttribute(lambda o: o.customer.email if o.customer else "")
    customer_phone = ""
    warehouse = None
    status = SalesOrderStatus.DRAFT
    priority = SalesOrderPriority.NORMAL
    source = SalesOrderSource.MANUAL
    approval_status = ApprovalStatus.NOT_REQUIRED
    reservation_policy = ReservationPolicy.ON_CONFIRM
    payment_terms = PaymentTerms.NET_30
    shipping_method = ShippingMethod.STANDARD
    tax_mode = TaxMode.EXCLUSIVE
    discount_type = DiscountType.NONE
    currency = "KES"
    exchange_rate = 1
    subtotal = 0
    discount_amount = 0
    discount_percent = 0
    tax_amount = 0
    shipping_amount = 0
    total_amount = 0
    paid_amount = 0
    balance_due = 0
    total_ordered_quantity = 0
    total_fulfilled_quantity = 0
    total_dispatched_quantity = 0
    total_returned_quantity = 0
    expected_dispatch_at = None
    confirmed_at = None
    fulfilled_at = None
    dispatched_at = None
    completed_at = None
    cancelled_at = None
    expires_at = None
    cancellation_reason = ""
    cancellation_reason_code = ""
    hold_reason = ""
    shipping_address = factory.LazyFunction(dict)
    billing_address = factory.LazyFunction(dict)
    contact_info = factory.LazyFunction(dict)
    notes = ""
    internal_notes = ""
    tags = factory.LazyFunction(list)
    metadata = factory.LazyFunction(dict)
    idempotency_key = ""
    version = 1


class ApprovedSalesOrderFactory(SalesOrderFactory):
    status = SalesOrderStatus.APPROVED
    approval_status = ApprovalStatus.APPROVED


class ConfirmedSalesOrderFactory(SalesOrderFactory):
    status = SalesOrderStatus.CONFIRMED


class ReservedSalesOrderFactory(SalesOrderFactory):
    status = SalesOrderStatus.RESERVED


class DispatchedSalesOrderFactory(SalesOrderFactory):
    status = SalesOrderStatus.DISPATCHED