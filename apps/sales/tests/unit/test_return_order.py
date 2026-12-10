# apps/sales/tests/unit/test_return_order.py

import pytest
from django.utils import timezone

from apps.sales.constants import ReturnReason, ReturnStatus
from apps.sales.models import ReturnOrder
from apps.sales.tests.factories.return_order import (
    ApprovedReturnOrderFactory,
    ReceivedReturnOrderFactory,
    ReturnOrderFactory,
)


@pytest.mark.django_db
def test_return_created_with_requested_status(sales_order):
    ret = ReturnOrderFactory(order=sales_order)
    assert ret.pk is not None
    assert ret.status == ReturnStatus.REQUESTED
    assert ret.reason == ReturnReason.DAMAGED


@pytest.mark.django_db
def test_return_number_unique_per_tenant(sales_tenant):
    from django.db import IntegrityError
    ReturnOrderFactory(order__tenant=sales_tenant, return_number="RT-DUP-001")
    with pytest.raises(IntegrityError):
        ReturnOrderFactory(order__tenant=sales_tenant, return_number="RT-DUP-001")


@pytest.mark.django_db
def test_negative_quantity_returned_rejected(sales_order):
    from django.db import IntegrityError
    with pytest.raises(IntegrityError):
        ReturnOrderFactory(order=sales_order, quantity_returned=-1)


@pytest.mark.django_db
def test_negative_refund_rejected(sales_order):
    from django.db import IntegrityError
    with pytest.raises(IntegrityError):
        ReturnOrderFactory(order=sales_order, refund_amount=-1)


@pytest.mark.django_db
def test_open_scope(sales_order):
    requested = ReturnOrderFactory(order=sales_order, status=ReturnStatus.REQUESTED)
    approved = ApprovedReturnOrderFactory(order=sales_order)
    completed = ReturnOrderFactory(order=sales_order, status=ReturnStatus.COMPLETED)
    qs = ReturnOrder.objects.for_tenant(sales_order.tenant).open()
    ids = set(qs.values_list("pk", flat=True))
    assert requested.pk in ids
    assert approved.pk in ids
    assert completed.pk not in ids


@pytest.mark.django_db
def test_terminal_scope(sales_order):
    completed = ReturnOrderFactory(order=sales_order, status=ReturnStatus.COMPLETED)
    requested = ReturnOrderFactory(order=sales_order, status=ReturnStatus.REQUESTED)
    qs = ReturnOrder.objects.for_tenant(sales_order.tenant).terminal()
    ids = set(qs.values_list("pk", flat=True))
    assert completed.pk in ids
    assert requested.pk not in ids


@pytest.mark.django_db
def test_requiring_approval_scope(sales_order):
    pending = ReturnOrderFactory(order=sales_order, status=ReturnStatus.REQUESTED)
    approved = ApprovedReturnOrderFactory(order=sales_order)
    qs = ReturnOrder.objects.for_tenant(sales_order.tenant).requiring_approval()
    ids = set(qs.values_list("pk", flat=True))
    assert pending.pk in ids
    assert approved.pk not in ids


@pytest.mark.django_db
def test_requiring_receipt_scope(sales_order):
    approved = ApprovedReturnOrderFactory(order=sales_order)
    received = ReceivedReturnOrderFactory(order=sales_order)
    qs = ReturnOrder.objects.for_tenant(sales_order.tenant).requiring_receipt()
    ids = set(qs.values_list("pk", flat=True))
    assert approved.pk in ids
    assert received.pk not in ids


@pytest.mark.django_db
def test_overdue_with_window(sales_order):
    old = ReturnOrderFactory(order=sales_order, status=ReturnStatus.REQUESTED)
    ReturnOrder.all_objects.filter(pk=old.pk).update(created_at=timezone.now() - timezone.timedelta(days=60))
    old.refresh_from_db()
    new = ReturnOrderFactory(order=sales_order, status=ReturnStatus.REQUESTED)
    qs = ReturnOrder.objects.for_tenant(sales_order.tenant).overdue(window_days=30)
    ids = set(qs.values_list("pk", flat=True))
    assert old.pk in ids
    assert new.pk not in ids


@pytest.mark.django_db
def test_by_reason_filters_correctly(sales_order):
    damaged = ReturnOrderFactory(order=sales_order, reason=ReturnReason.DAMAGED)
    other = ReturnOrderFactory(order=sales_order, reason=ReturnReason.WRONG_ITEM)
    qs = ReturnOrder.objects.for_tenant(sales_order.tenant).by_reason(ReturnReason.DAMAGED)
    ids = set(qs.values_list("pk", flat=True))
    assert damaged.pk in ids
    assert other.pk not in ids