# apps/sales/tests/test_smoke.py

from apps.sales.models import (
    Customer,
    CustomerContact,
    Dispatch,
    Fulfilment,
    Reservation,
    ReturnOrder,
    SalesOrder,
    SalesOrderLine,
    SalesPolicy,
)


def test_sales_tenant_factory(sales_tenant):
    assert sales_tenant.pk is not None
    assert sales_tenant.slug == "sales-test"


def test_sales_actor_permissions_populated(sales_actor):
    assert sales_actor.is_authenticated
    assert "sales.order.view" in sales_actor.permission_codes
    assert "sales.order.create" in sales_actor.permission_codes
    assert "sales.customer.view" in sales_actor.permission_codes


def test_warehouse_created(sales_warehouse):
    assert sales_warehouse.pk is not None
    assert sales_warehouse.tenant_id is not None


def test_customer_factory(sales_customer):
    assert sales_customer.pk is not None
    assert sales_customer.status == "active"


def test_sales_order_factory(sales_order):
    assert sales_order.pk is not None
    assert sales_order.tenant_id is not None
    assert sales_order.status == "draft"


def test_sales_order_isolated_between_tenants(sales_order, other_sales_order):
    assert sales_order.tenant_id != other_sales_order.tenant_id
    assert SalesOrder.objects.for_tenant(sales_order.tenant).filter(pk=sales_order.pk).exists()
    assert not SalesOrder.objects.for_tenant(sales_order.tenant).filter(pk=other_sales_order.pk).exists()
    assert not SalesOrder.objects.for_tenant(other_sales_order.tenant).filter(pk=sales_order.pk).exists()


def test_customer_isolated_between_tenants(sales_customer, other_sales_customer):
    assert Customer.objects.for_tenant(sales_customer.tenant).filter(pk=sales_customer.pk).exists()
    assert not Customer.objects.for_tenant(sales_customer.tenant).filter(pk=other_sales_customer.pk).exists()


def test_sales_order_line_factory(sales_order):
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory
    line = SalesOrderLineFactory(order=sales_order)
    assert line.pk is not None
    assert line.order_id == sales_order.pk
    assert line.tenant_id == sales_order.tenant_id


def test_reservation_factory(sales_order):
    from apps.sales.tests.factories.reservation import ReservationFactory
    reservation = ReservationFactory(order=sales_order)
    assert reservation.pk is not None
    assert reservation.status == "active"
    assert reservation.quantity_reserved > 0


def test_fulfilment_factory(sales_order):
    from apps.sales.tests.factories.fulfilment import FulfilmentFactory
    fulfilment = FulfilmentFactory(order=sales_order)
    assert fulfilment.pk is not None
    assert fulfilment.status == "pending"


def test_dispatch_factory(sales_order):
    from apps.sales.tests.factories.dispatch import DispatchFactory
    dispatch = DispatchFactory(order=sales_order)
    assert dispatch.pk is not None
    assert dispatch.status == "draft"


def test_return_order_factory(sales_order):
    from apps.sales.tests.factories.return_order import ReturnOrderFactory
    ret = ReturnOrderFactory(order=sales_order)
    assert ret.pk is not None
    assert ret.status == "requested"


def test_sales_policy_factory(sales_tenant):
    from apps.sales.tests.factories.sales_policy import SalesPolicyFactory
    policy = SalesPolicyFactory(tenant=sales_tenant)
    assert policy.pk is not None
    assert policy.is_enabled is True


def test_all_models_isolated_for_empty_tenant(other_sales_tenant, sales_order):
    for model in (SalesOrder, SalesOrderLine, Reservation, Fulfilment, Dispatch, ReturnOrder, Customer, CustomerContact, SalesPolicy):
        assert model.objects.for_tenant(other_sales_tenant).count() == 0