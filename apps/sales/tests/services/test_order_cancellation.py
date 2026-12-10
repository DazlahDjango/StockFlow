# apps/sales/tests/services/test_order_cancellation.py

import pytest

from apps.sales.constants import CancellationReason, CancellationStatus, SalesOrderStatus
from apps.sales.exceptions import (
    CancellationAlreadyResolved,
    OrderNotCancellable,
    SalesValidationError,
)
from apps.sales.services.order.order_cancellation import OrderCancellationService
from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory, SalesOrderFactory


@pytest.mark.django_db
def test_request_cancellation(sales_actor, sales_tenant):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant)
    cancellation = OrderCancellationService.request_cancellation(actor=sales_actor, order=order, reason=CancellationReason.CUSTOMER_REQUEST)
    assert cancellation.status == CancellationStatus.REQUESTED


@pytest.mark.django_db
def test_request_rejects_other_without_details(sales_actor, sales_tenant):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant)
    with pytest.raises(SalesValidationError):
        OrderCancellationService.request_cancellation(actor=sales_actor, order=order, reason=CancellationReason.OTHER, reason_details="")


@pytest.mark.django_db
def test_approve_cancellation_transitions_order(sales_actor, sales_tenant):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant)
    cancellation = OrderCancellationService.request_cancellation(actor=sales_actor, order=order, reason=CancellationReason.CUSTOMER_REQUEST)
    approved = OrderCancellationService.approve_cancellation(actor=sales_actor, cancellation=cancellation)
    assert approved.status == CancellationStatus.COMPLETED
    order.refresh_from_db()
    assert order.status == SalesOrderStatus.CANCELLED


@pytest.mark.django_db
def test_reject_cancellation(sales_actor, sales_tenant):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant)
    cancellation = OrderCancellationService.request_cancellation(actor=sales_actor, order=order, reason=CancellationReason.CUSTOMER_REQUEST)
    rejected = OrderCancellationService.reject_cancellation(actor=sales_actor, cancellation=cancellation, reason="customer changed mind")
    assert rejected.status == CancellationStatus.REJECTED


@pytest.mark.django_db
def test_reject_requires_reason(sales_actor, sales_tenant):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant)
    cancellation = OrderCancellationService.request_cancellation(actor=sales_actor, order=order, reason=CancellationReason.CUSTOMER_REQUEST)
    with pytest.raises(SalesValidationError):
        OrderCancellationService.reject_cancellation(actor=sales_actor, cancellation=cancellation, reason="")


@pytest.mark.django_db
def test_cancel_direct(sales_actor, sales_tenant):
    order = ConfirmedSalesOrderFactory(tenant=sales_tenant)
    cancelled = OrderCancellationService.cancel_direct(actor=sales_actor, order=order, reason=CancellationReason.CUSTOMER_REQUEST)
    assert cancelled.status == SalesOrderStatus.CANCELLED


@pytest.mark.django_db
def test_cancel_rejects_completed(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.COMPLETED)
    with pytest.raises(OrderNotCancellable):
        OrderCancellationService.cancel_direct(actor=sales_actor, order=order, reason=CancellationReason.CUSTOMER_REQUEST)