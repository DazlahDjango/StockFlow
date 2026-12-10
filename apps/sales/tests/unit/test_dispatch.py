# apps/sales/tests/unit/test_dispatch.py

import pytest

from apps.sales.constants import DispatchStatus
from apps.sales.models import Dispatch
from apps.sales.tests.factories.dispatch import (
    DeliveredDispatchFactory,
    DispatchFactory,
    InTransitDispatchFactory,
)


@pytest.mark.django_db
def test_dispatch_created_with_draft_status(sales_order):
    dispatch = DispatchFactory(order=sales_order)
    assert dispatch.pk is not None
    assert dispatch.status == DispatchStatus.DRAFT


@pytest.mark.django_db
def test_dispatch_number_unique_per_tenant(sales_tenant):
    from django.db import IntegrityError
    DispatchFactory(order__tenant=sales_tenant, dispatch_number="DS-DUP-001")
    with pytest.raises(IntegrityError):
        DispatchFactory(order__tenant=sales_tenant, dispatch_number="DS-DUP-001")


@pytest.mark.django_db
def test_negative_quantity_dispatched_rejected(sales_order):
    from django.db import IntegrityError
    with pytest.raises(IntegrityError):
        DispatchFactory(order=sales_order, quantity_dispatched=-1)


@pytest.mark.django_db
def test_in_transit_scope(sales_order):
    in_transit = InTransitDispatchFactory(order=sales_order)
    draft = DispatchFactory(order=sales_order)
    qs = Dispatch.objects.for_tenant(sales_order.tenant).in_transit()
    ids = set(qs.values_list("pk", flat=True))
    assert in_transit.pk in ids
    assert draft.pk not in ids


@pytest.mark.django_db
def test_active_scope_excludes_delivered(sales_order):
    active = InTransitDispatchFactory(order=sales_order)
    delivered = DeliveredDispatchFactory(order=sales_order)
    qs = Dispatch.objects.for_tenant(sales_order.tenant).active()
    ids = set(qs.values_list("pk", flat=True))
    assert active.pk in ids
    assert delivered.pk not in ids


@pytest.mark.django_db
def test_terminal_scope_includes_delivered(sales_order):
    delivered = DeliveredDispatchFactory(order=sales_order)
    qs = Dispatch.objects.for_tenant(sales_order.tenant).terminal()
    assert delivered.pk in set(qs.values_list("pk", flat=True))


@pytest.mark.django_db
def test_by_tracking_number(sales_order):
    target = DispatchFactory(order=sales_order, tracking_number="TRACK-123")
    other = DispatchFactory(order=sales_order, tracking_number="TRACK-999")
    qs = Dispatch.objects.for_tenant(sales_order.tenant).by_tracking_number("TRACK-123")
    ids = set(qs.values_list("pk", flat=True))
    assert target.pk in ids
    assert other.pk not in ids


@pytest.mark.django_db
def test_by_order_scopes_correctly(sales_order, other_sales_order):
    mine = DispatchFactory(order=sales_order)
    other = DispatchFactory(order=other_sales_order)
    ids = set(Dispatch.objects.for_tenant(sales_order.tenant).by_order(sales_order).values_list("pk", flat=True))
    assert mine.pk in ids
    assert other.pk not in ids