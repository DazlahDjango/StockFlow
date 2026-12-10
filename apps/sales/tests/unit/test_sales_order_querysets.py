# apps/sales/tests/unit/test_sales_order_querysets.py

import pytest
from django.utils import timezone

from apps.sales.constants import (
    ApprovalStatus,
    SalesOrderPriority,
    SalesOrderStatus,
)
from apps.sales.models import SalesOrder
from apps.sales.tests.factories.sales_order import (
    ApprovedSalesOrderFactory,
    ConfirmedSalesOrderFactory,
    DispatchedSalesOrderFactory,
    SalesOrderFactory,
)


@pytest.mark.django_db
def test_default_manager_excludes_soft_deleted(sales_tenant):
    live = SalesOrderFactory(tenant=sales_tenant)
    dead = SalesOrderFactory(tenant=sales_tenant)
    dead.soft_delete()
    qs = SalesOrder.objects.for_tenant(sales_tenant)
    ids = set(qs.values_list("pk", flat=True))
    assert live.pk in ids
    assert dead.pk not in ids


@pytest.mark.django_db
def test_by_status_returns_matching_rows(sales_tenant):
    draft = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.DRAFT)
    confirmed = ConfirmedSalesOrderFactory(tenant=sales_tenant)
    qs = SalesOrder.objects.for_tenant(sales_tenant).by_status(SalesOrderStatus.CONFIRMED)
    assert set(qs.values_list("pk", flat=True)) == {confirmed.pk}
    assert draft.pk not in set(qs.values_list("pk", flat=True))


@pytest.mark.django_db
def test_by_statuses_accepts_multiple(sales_tenant):
    ConfirmedSalesOrderFactory(tenant=sales_tenant)
    ApprovedSalesOrderFactory(tenant=sales_tenant)
    SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.DRAFT)
    qs = SalesOrder.objects.for_tenant(sales_tenant).by_statuses([SalesOrderStatus.CONFIRMED, SalesOrderStatus.APPROVED])
    assert qs.count() == 2


@pytest.mark.django_db
def test_open_and_closed_partition_the_correctly(sales_tenant):
    confirmed = ConfirmedSalesOrderFactory(tenant=sales_tenant)
    draft = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.DRAFT)
    cancelled = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.CANCELLED)
    open_qs = SalesOrder.objects.for_tenant(sales_tenant).open()
    closed_qs = SalesOrder.objects.for_tenant(sales_tenant).closed()
    assert confirmed.pk in set(open_qs.values_list("pk", flat=True))
    assert cancelled.pk in set(closed_qs.values_list("pk", flat=True))
    assert draft.pk not in set(open_qs.values_list("pk", flat=True))


@pytest.mark.django_db
def test_pending_approval_filters_correctly(sales_tenant):
    pending = SalesOrderFactory(
        tenant=sales_tenant,
        status=SalesOrderStatus.PENDING_APPROVAL,
        approval_status=ApprovalStatus.PENDING,
    )
    not_pending = SalesOrderFactory(
        tenant=sales_tenant,
        status=SalesOrderStatus.PENDING_APPROVAL,
        approval_status=ApprovalStatus.APPROVED,
    )
    qs = SalesOrder.objects.for_tenant(sales_tenant).pending_approval()
    assert set(qs.values_list("pk", flat=True)) == {pending.pk}


@pytest.mark.django_db
def test_on_hold_filters_correctly(sales_tenant):
    held = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.ON_HOLD)
    live = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.CONFIRMED)
    qs = SalesOrder.objects.for_tenant(sales_tenant).on_hold()
    assert set(qs.values_list("pk", flat=True)) == {held.pk}


@pytest.mark.django_db
def test_overdue_filters_on_expected_dispatch(sales_tenant):
    overdue = SalesOrderFactory(
        tenant=sales_tenant,
        status=SalesOrderStatus.CONFIRMED,
        expected_dispatch_at=timezone.now() - timezone.timedelta(days=1),
    )
    on_time = SalesOrderFactory(
        tenant=sales_tenant,
        status=SalesOrderStatus.CONFIRMED,
        expected_dispatch_at=timezone.now() + timezone.timedelta(days=1),
    )
    qs = SalesOrder.objects.for_tenant(sales_tenant).overdue()
    ids = set(qs.values_list("pk", flat=True))
    assert overdue.pk in ids
    assert on_time.pk not in ids


@pytest.mark.django_db
def test_expiring_before_filters_correctly(sales_tenant):
    soon = SalesOrderFactory(
        tenant=sales_tenant,
        status=SalesOrderStatus.CONFIRMED,
        expires_at=timezone.now() + timezone.timedelta(hours=1),
    )
    later = SalesOrderFactory(
        tenant=sales_tenant,
        status=SalesOrderStatus.CONFIRMED,
        expires_at=timezone.now() + timezone.timedelta(days=7),
    )
    qs = SalesOrder.objects.for_tenant(sales_tenant).expiring_before(timezone.now() + timezone.timedelta(hours=2))
    ids = set(qs.values_list("pk", flat=True))
    assert soon.pk in ids
    assert later.pk not in ids


@pytest.mark.django_db
def test_search_matches_order_number_and_customer(sales_tenant):
    target = SalesOrderFactory(tenant=sales_tenant, order_number="SO-SEARCH-42")
    SalesOrderFactory(tenant=sales_tenant, order_number="SO-OTHER-99")
    qs = SalesOrder.objects.for_tenant(sales_tenant).search("SEARCH")
    assert set(qs.values_list("pk", flat=True)) == {target.pk}


@pytest.mark.django_db
def test_high_priority_filters_correctly(sales_tenant):
    urgent = SalesOrderFactory(tenant=sales_tenant, priority=SalesOrderPriority.URGENT)
    normal = SalesOrderFactory(tenant=sales_tenant, priority=SalesOrderPriority.NORMAL)
    qs = SalesOrder.objects.for_tenant(sales_tenant).high_priority()
    ids = set(qs.values_list("pk", flat=True))
    assert urgent.pk in ids
    assert normal.pk not in ids


@pytest.mark.django_db
def test_with_full_detail_prefetches_relations(sales_order):
    from django.db import connection
    from django.test.utils import CaptureQueriesContext
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    SalesOrderLineFactory(order=sales_order)
    with CaptureQueriesContext(connection) as ctx:
        order = SalesOrder.objects.for_tenant(sales_order.tenant).with_full_detail().get(pk=sales_order.pk)
        list(order.lines.all())
        list(order.reservations.all())
        list(order.fulfilments.all())
        list(order.dispatches.all())
        list(order.returns.all())
    # 1 query for the order + 1 per prefetch; without prefetching it would be 1 + N per relation
    assert len(ctx) <= 7


@pytest.mark.django_db
def test_newest_first_orders_by_created_desc(sales_tenant):
    first = SalesOrderFactory(tenant=sales_tenant)
    second = SalesOrderFactory(tenant=sales_tenant)
    qs = list(SalesOrder.objects.for_tenant(sales_tenant).newest_first().values_list("pk", flat=True))
    assert qs[0] == second.pk
    assert qs[1] == first.pk


@pytest.mark.django_db
def test_ordered_by_priority_sorts_urgent_first(sales_tenant):
    normal = SalesOrderFactory(tenant=sales_tenant, priority=SalesOrderPriority.NORMAL)
    urgent = SalesOrderFactory(tenant=sales_tenant, priority=SalesOrderPriority.URGENT)
    qs = list(SalesOrder.objects.for_tenant(sales_tenant).ordered_by_priority().values_list("pk", flat=True))
    assert qs.index(urgent.pk) < qs.index(normal.pk)


@pytest.mark.django_db
def test_for_tenant_scopes_to_tenant(sales_tenant, other_sales_tenant):
    mine = SalesOrderFactory(tenant=sales_tenant)
    other = SalesOrderFactory(tenant=other_sales_tenant)
    ids = set(SalesOrder.objects.for_tenant(sales_tenant).values_list("pk", flat=True))
    assert mine.pk in ids
    assert other.pk not in ids


@pytest.mark.django_db
def test_dispatched_orders_are_not_open(sales_tenant):
    dispatched = DispatchedSalesOrderFactory(tenant=sales_tenant)
    qs = SalesOrder.objects.for_tenant(sales_tenant).open()
    assert dispatched.pk not in set(qs.values_list("pk", flat=True))