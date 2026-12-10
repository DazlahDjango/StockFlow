# apps/sales/tests/unit/test_fulfilment.py

import pytest

from apps.sales.constants import FulfilmentStatus
from apps.sales.models import Fulfilment
from apps.sales.tests.factories.fulfilment import (
    DispatchedFulfilmentFactory,
    FulfilmentFactory,
    ReadyForDispatchFulfilmentFactory,
)


@pytest.mark.django_db
def test_fulfilment_created_with_pending_status(sales_order):
    fulfilment = FulfilmentFactory(order=sales_order)
    assert fulfilment.pk is not None
    assert fulfilment.status == FulfilmentStatus.PENDING
    assert fulfilment.quantity_fulfilled == 0


@pytest.mark.django_db
def test_fulfilment_number_unique_per_tenant(sales_tenant):
    from django.db import IntegrityError
    FulfilmentFactory(order__tenant=sales_tenant, fulfilment_number="FL-DUP-001")
    with pytest.raises(IntegrityError):
        FulfilmentFactory(order__tenant=sales_tenant, fulfilment_number="FL-DUP-001")


@pytest.mark.django_db
def test_negative_required_quantity_rejected(sales_order):
    from django.db import IntegrityError
    with pytest.raises(IntegrityError):
        FulfilmentFactory(order=sales_order, quantity_required=-1)


@pytest.mark.django_db
def test_active_scope_excludes_terminal(sales_order):
    pending = FulfilmentFactory(order=sales_order, status=FulfilmentStatus.PENDING)
    dispatched = DispatchedFulfilmentFactory(order=sales_order)
    qs = Fulfilment.objects.for_tenant(sales_order.tenant).active()
    ids = set(qs.values_list("pk", flat=True))
    assert pending.pk in ids
    assert dispatched.pk not in ids


@pytest.mark.django_db
def test_terminal_scope_includes_dispatched(sales_order):
    dispatched = DispatchedFulfilmentFactory(order=sales_order)
    qs = Fulfilment.objects.for_tenant(sales_order.tenant).terminal()
    assert dispatched.pk in set(qs.values_list("pk", flat=True))


@pytest.mark.django_db
def test_requiring_pick_includes_pending(sales_order):
    pending = FulfilmentFactory(order=sales_order, status=FulfilmentStatus.PENDING)
    packed = FulfilmentFactory(order=sales_order, status=FulfilmentStatus.PACKED)
    qs = Fulfilment.objects.for_tenant(sales_order.tenant).requiring_pick()
    ids = set(qs.values_list("pk", flat=True))
    assert pending.pk in ids
    assert packed.pk not in ids


@pytest.mark.django_db
def test_requiring_dispatch_includes_ready(sales_order):
    ready = ReadyForDispatchFulfilmentFactory(order=sales_order)
    qs = Fulfilment.objects.for_tenant(sales_order.tenant).requiring_dispatch()
    assert ready.pk in set(qs.values_list("pk", flat=True))


@pytest.mark.django_db
def test_by_order_scopes_correctly(sales_order, other_sales_order):
    mine = FulfilmentFactory(order=sales_order)
    other = FulfilmentFactory(order=other_sales_order)
    ids = set(Fulfilment.objects.for_tenant(sales_order.tenant).by_order(sales_order).values_list("pk", flat=True))
    assert mine.pk in ids
    assert other.pk not in ids


@pytest.mark.django_db
def test_by_warehouse_scopes_correctly(sales_order, sales_warehouse):
    mine = FulfilmentFactory(order=sales_order, warehouse=sales_warehouse)
    qs = Fulfilment.objects.for_tenant(sales_order.tenant).by_warehouse(sales_warehouse)
    assert mine.pk in set(qs.values_list("pk", flat=True))