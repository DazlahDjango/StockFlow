# apps/sales/tests/factories/sales_order_line.py

import factory
from factory.django import DjangoModelFactory

from apps.sales.constants import DiscountType, SalesOrderLineStatus
from apps.sales.models import SalesOrderLine


class SalesOrderLineFactory(DjangoModelFactory):
    class Meta:
        model = SalesOrderLine

    tenant = factory.LazyAttribute(lambda o: o.order.tenant)
    order = factory.SubFactory("apps.sales.tests.factories.sales_order.SalesOrderFactory")
    position = factory.Sequence(lambda n: n)
    product = factory.SubFactory(
        "apps.catalog.tests.factories.ProductFactory",
        tenant=factory.SelfAttribute("..tenant"),
    )
    product_variant_id = None
    sku = factory.Sequence(lambda n: f"SKU-{n:06d}")
    product_name = factory.Sequence(lambda n: f"Product {n}")
    unit_of_measure_id = None
    warehouse = factory.LazyAttribute(lambda o: o.order.warehouse)
    status = SalesOrderLineStatus.PENDING
    quantity_ordered = 10
    quantity_reserved = 0
    quantity_fulfilled = 0
    quantity_dispatched = 0
    quantity_returned = 0
    quantity_backordered = 0
    unit_price = 100
    discount_type = DiscountType.NONE
    discount_percent = 0
    discount_amount = 0
    tax_rate = 0
    tax_amount = 0
    subtotal = 1000
    total_amount = 1000
    unit_cost = 0
    notes = ""
    metadata = factory.LazyFunction(dict)


class ReservedSalesOrderLineFactory(SalesOrderLineFactory):
    status = SalesOrderLineStatus.RESERVED
    quantity_reserved = 10


class DispatchedSalesOrderLineFactory(SalesOrderLineFactory):
    status = SalesOrderLineStatus.DISPATCHED
    quantity_reserved = 10
    quantity_fulfilled = 10
    quantity_dispatched = 10