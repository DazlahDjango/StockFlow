# apps/sales/tests/unit/test_sales_order_models.py

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.sales.constants import SalesOrderStatus
from apps.sales.models import SalesOrder
from apps.sales.tests.factories.sales_order import SalesOrderFactory


@pytest.mark.django_db
def test_sales_order_created_with_defaults(sales_order):
    assert sales_order.pk is not None
    assert sales_order.status == SalesOrderStatus.DRAFT
    assert sales_order.version == 1
    assert sales_order.is_deleted is False
    assert sales_order.total_ordered_quantity == 0
    assert sales_order.balance_due == 0


@pytest.mark.django_db
def test_sales_order_str_includes_number_and_status(sales_order):
    assert sales_order.order_number in str(sales_order)
    assert sales_order.status in str(sales_order)


@pytest.mark.django_db
def test_order_number_unique_per_tenant(sales_tenant):
    first = SalesOrderFactory(tenant=sales_tenant, order_number="SO-DUP-0001")
    with pytest.raises(IntegrityError):
        SalesOrderFactory(tenant=sales_tenant, order_number="SO-DUP-0001")


@pytest.mark.django_db
def test_order_number_can_repeat_across_tenants(sales_tenant, other_sales_tenant):
    a = SalesOrderFactory(tenant=sales_tenant, order_number="SO-SHARED-0001")
    b = SalesOrderFactory(tenant=other_sales_tenant, order_number="SO-SHARED-0001")
    assert a.pk != b.pk


@pytest.mark.django_db
def test_idempotency_key_unique_per_tenant(sales_tenant):
    SalesOrderFactory(tenant=sales_tenant, idempotency_key="idem-abc")
    with pytest.raises(IntegrityError):
        SalesOrderFactory(tenant=sales_tenant, idempotency_key="idem-abc")


@pytest.mark.django_db
def test_idempotency_key_allows_blank(sales_tenant):
    a = SalesOrderFactory(tenant=sales_tenant, idempotency_key="")
    b = SalesOrderFactory(tenant=sales_tenant, idempotency_key="")
    assert a.pk != b.pk


@pytest.mark.django_db
def test_negative_total_amount_rejected(sales_tenant):
    with pytest.raises(IntegrityError):
        SalesOrderFactory(tenant=sales_tenant, total_amount=-1)


@pytest.mark.django_db
def test_negative_balance_due_rejected(sales_tenant):
    with pytest.raises(IntegrityError):
        SalesOrderFactory(tenant=sales_tenant, balance_due=-1)


@pytest.mark.django_db
def test_soft_delete_hides_from_default_manager(sales_order):
    assert SalesOrder.objects.filter(pk=sales_order.pk).exists()
    sales_order.soft_delete()
    assert not SalesOrder.objects.filter(pk=sales_order.pk).exists()
    assert SalesOrder.all_objects.filter(pk=sales_order.pk).exists()


@pytest.mark.django_db
def test_restore_brings_record_back(sales_order):
    sales_order.soft_delete()
    sales_order.restore()
    assert SalesOrder.objects.filter(pk=sales_order.pk).exists()


@pytest.mark.django_db
def test_for_tenant_returns_none_when_tenant_missing(sales_tenant):
    SalesOrderFactory(tenant=sales_tenant)
    assert SalesOrder.objects.for_tenant(None).count() == 0


@pytest.mark.django_db
def test_str_with_no_customer_still_works(sales_order):
    sales_order.customer = None
    sales_order.save(update_fields=["customer"])
    assert sales_order.order_number in str(sales_order)