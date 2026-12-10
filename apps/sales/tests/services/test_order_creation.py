# apps/sales/tests/services/test_order_creation.py

from decimal import Decimal

import pytest

from apps.sales.constants import SalesOrderStatus
from apps.sales.exceptions import CustomerBlacklisted, CustomerNotActive, SalesValidationError
from apps.sales.models import SalesOrder
from apps.sales.services.order.order_creation import OrderCreationService
from apps.sales.tests.factories.customer import BlacklistedCustomerFactory, CustomerFactory, SuspendedCustomerFactory


def _lines(sku="SKU-001", quantity="2", unit_price="100.00", tax_rate="0"):
    return [{"sku": sku, "quantity": quantity, "unit_price": unit_price, "tax_rate": tax_rate}]


@pytest.mark.django_db
def test_create_order_minimal(sales_actor, sales_tenant):
    order = OrderCreationService.create_order(actor=sales_actor, data={}, lines=_lines())
    assert order.pk is not None
    assert str(order.tenant_id) == str(sales_tenant.pk)
    assert order.status == SalesOrderStatus.DRAFT
    assert order.lines.active().count() == 1


@pytest.mark.django_db
def test_create_order_computes_totals(sales_actor):
    order = OrderCreationService.create_order(actor=sales_actor, data={}, lines=[{"sku": "SKU-X", "quantity": "3", "unit_price": "50.00", "tax_rate": "10"}])
    line = order.lines.get()
    assert line.subtotal == Decimal("150.00")
    assert line.tax_amount == Decimal("15.00")
    assert line.total_amount == Decimal("165.00")
    assert order.total_amount == Decimal("165.00")
    assert order.balance_due == Decimal("165.00")


@pytest.mark.django_db
def test_create_order_rejects_empty_lines(sales_actor):
    with pytest.raises(SalesValidationError):
        OrderCreationService.create_order(actor=sales_actor, data={}, lines=[])


@pytest.mark.django_db
def test_create_order_rejects_negative_quantity(sales_actor):
    with pytest.raises(Exception):
        OrderCreationService.create_order(actor=sales_actor, data={}, lines=[{"sku": "SKU", "quantity": "-1", "unit_price": "10"}])


@pytest.mark.django_db
def test_create_order_assigns_sequential_numbers(sales_actor):
    a = OrderCreationService.create_order(actor=sales_actor, data={}, lines=_lines())
    b = OrderCreationService.create_order(actor=sales_actor, data={}, lines=_lines())
    assert a.order_number != b.order_number


@pytest.mark.django_db
def test_create_order_with_customer(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant)
    order = OrderCreationService.create_order(actor=sales_actor, data={}, customer_id=customer.pk, lines=_lines())
    assert order.customer_id == customer.pk


@pytest.mark.django_db
def test_create_order_rejects_blacklisted_customer(sales_actor, sales_tenant):
    customer = BlacklistedCustomerFactory(tenant=sales_tenant)
    with pytest.raises(CustomerBlacklisted):
        OrderCreationService.create_order(actor=sales_actor, data={}, customer_id=customer.pk, lines=_lines())


@pytest.mark.django_db
def test_create_order_rejects_suspended_customer(sales_actor, sales_tenant):
    customer = SuspendedCustomerFactory(tenant=sales_tenant)
    with pytest.raises(CustomerNotActive):
        OrderCreationService.create_order(actor=sales_actor, data={}, customer_id=customer.pk, lines=_lines())


@pytest.mark.django_db
def test_create_order_idempotent(sales_actor):
    first = OrderCreationService.create_order(actor=sales_actor, data={}, lines=_lines(), idempotency_key="idem-1")
    second = OrderCreationService.create_order(actor=sales_actor, data={}, lines=_lines(), idempotency_key="idem-1")
    assert first.pk == second.pk
    assert SalesOrder.objects.for_tenant(sales_actor.tenant_id).filter(idempotency_key="idem-1").count() == 1


@pytest.mark.django_db
def test_create_order_isolated_by_tenant(sales_actor, other_sales_actor, sales_tenant, other_sales_tenant):
    mine = OrderCreationService.create_order(actor=sales_actor, data={}, lines=_lines())
    other = OrderCreationService.create_order(actor=other_sales_actor, data={}, lines=_lines())
    assert SalesOrder.objects.for_tenant(sales_tenant).filter(pk=mine.pk).exists()
    assert not SalesOrder.objects.for_tenant(sales_tenant).filter(pk=other.pk).exists()


@pytest.mark.django_db
def test_create_order_emits_audit(sales_actor):
    from apps.common.models import AuditEvent
    before = AuditEvent.objects.filter(target_type__startswith="sales.").count()
    OrderCreationService.create_order(actor=sales_actor, data={}, lines=_lines())
    assert AuditEvent.objects.filter(target_type__startswith="sales.").count() > before


@pytest.mark.django_db
def test_create_from_quotation(sales_actor, sales_order):
    from apps.sales.constants import SalesOrderSource
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory
    SalesOrderLineFactory(order=sales_order, sku="Q-SKU", quantity_ordered=5, unit_price=20)
    new_order = OrderCreationService.create_from_quotation(actor=sales_actor, quotation_order=sales_order)
    assert new_order.pk != sales_order.pk
    assert new_order.source == SalesOrderSource.QUOTATION


@pytest.mark.django_db
def test_create_repeat_order(sales_actor, sales_order):
    from apps.sales.constants import SalesOrderSource
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory
    SalesOrderLineFactory(order=sales_order, sku="R-SKU", quantity_ordered=3, unit_price=15)
    new_order = OrderCreationService.create_repeat(actor=sales_actor, source_order=sales_order)
    assert new_order.pk != sales_order.pk
    assert new_order.source == SalesOrderSource.REPEAT