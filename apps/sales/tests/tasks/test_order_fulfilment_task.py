# apps/sales/tests/tasks/test_order_fulfilment_task.py

import pytest
from django.utils import timezone

from apps.sales.constants import SalesOrderStatus
from apps.sales.tasks.order_lifecycle import (
    expire_due_orders,
    expire_reservation_ttl_for_order,
    reconcile_order_state,
)


@pytest.mark.django_db
def test_expire_due_orders_expires_expired_only(expired_order, active_order):
    result = expire_due_orders()
    assert result["expired"] >= 1
    expired_order.refresh_from_db()
    active_order.refresh_from_db()
    assert expired_order.status == SalesOrderStatus.EXPIRED
    assert active_order.status == SalesOrderStatus.CONFIRMED


@pytest.mark.django_db
def test_expire_due_orders_scoped_to_tenant(expired_order, tenant):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    other = SalesOrderFactory(
        tenant=tenant,
        status=SalesOrderStatus.CONFIRMED,
        expires_at=timezone.now() - timezone.timedelta(hours=1),
        order_number="SO-TASK-OTHER-1",
    )
    SalesOrderLineFactory(order=other)

    expire_due_orders(tenant_id=tenant.pk)

    expired_order.refresh_from_db()
    other.refresh_from_db()
    assert expired_order.status == SalesOrderStatus.EXPIRED
    assert other.status == SalesOrderStatus.EXPIRED


@pytest.mark.django_db
def test_expire_due_orders_skips_draft_orders(tenant, warehouse, customer):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    draft = SalesOrderFactory(
        tenant=tenant,
        warehouse=warehouse,
        customer=customer,
        status=SalesOrderStatus.DRAFT,
        expires_at=timezone.now() - timezone.timedelta(hours=1),
    )
    SalesOrderLineFactory(order=draft)

    expire_due_orders()
    draft.refresh_from_db()
    assert draft.status == SalesOrderStatus.DRAFT


@pytest.mark.django_db
def test_expire_due_orders_skips_suspended_tenants(expired_order, tenant):
    from apps.tenants.models import Tenant

    Tenant.objects.filter(pk=tenant.pk).update(status="suspended")
    result = expire_due_orders(tenant_id=tenant.pk)
    expired_order.refresh_from_db()
    assert expired_order.status == SalesOrderStatus.CONFIRMED
    assert result["expired"] == 0


@pytest.mark.django_db
def test_reconcile_order_state_finds_no_active_lines(tenant, warehouse, customer):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    order = SalesOrderFactory(tenant=tenant, warehouse=warehouse, customer=customer, status=SalesOrderStatus.CONFIRMED)
    line = SalesOrderLineFactory(order=order)
    line.soft_delete()

    result = reconcile_order_state(tenant_id=tenant.pk)
    reasons = [d["reason"] for d in result["discrepancies"]]
    assert "no_active_lines" in reasons


@pytest.mark.django_db
def test_reconcile_order_state_finds_all_dispatched_but_open(tenant, warehouse, customer):
    from apps.sales.constants import SalesOrderLineStatus
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    order = SalesOrderFactory(tenant=tenant, warehouse=warehouse, customer=customer, status=SalesOrderStatus.CONFIRMED)
    SalesOrderLineFactory(order=order, status=SalesOrderLineStatus.DISPATCHED)

    result = reconcile_order_state(tenant_id=tenant.pk)
    discrepancies = [d for d in result["discrepancies"] if d["order_id"] == str(order.pk)]
    assert any(d["reason"] == "all_lines_dispatched_but_order_open" for d in discrepancies)


@pytest.mark.django_db
def test_reconcile_order_state_finds_all_cancelled_but_open(tenant, warehouse, customer):
    from apps.sales.constants import SalesOrderLineStatus
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    order = SalesOrderFactory(tenant=tenant, warehouse=warehouse, customer=customer, status=SalesOrderStatus.CONFIRMED)
    SalesOrderLineFactory(order=order, status=SalesOrderLineStatus.CANCELLED)

    result = reconcile_order_state(tenant_id=tenant.pk)
    discrepancies = [d for d in result["discrepancies"] if d["order_id"] == str(order.pk)]
    assert any(d["reason"] == "all_lines_cancelled_but_order_open" for d in discrepancies)


@pytest.mark.django_db
def test_reconcile_order_state_returns_empty_when_clean(active_order, tenant):
    result = reconcile_order_state(tenant_id=tenant.pk)
    assert result["count"] == 0


@pytest.mark.django_db
def test_expire_reservation_ttl_for_order_expires_reservations(expired_reservation):
    order_id = expired_reservation.order_id
    result = expire_reservation_ttl_for_order(order_id=str(order_id))
    assert result["expired"] >= 1
    expired_reservation.refresh_from_db()
    assert expired_reservation.status == "expired"


@pytest.mark.django_db
def test_expire_reservation_ttl_for_order_preserves_unexpired_reservations(active_reservation):
    result = expire_reservation_ttl_for_order(order_id=str(active_reservation.order_id))
    assert result["expired"] == 0
    active_reservation.refresh_from_db()
    assert active_reservation.status == "active"


@pytest.mark.django_db
def test_expire_reservation_ttl_for_order_unknown_order():
    result = expire_reservation_ttl_for_order(order_id="00000000-0000-0000-0000-000000000000")
    assert result["status"] == "not_found"


@pytest.mark.django_db
def test_expire_reservation_ttl_for_order_requires_id():
    with pytest.raises(ValueError):
        expire_reservation_ttl_for_order(order_id=None)