# apps/sales/tests/services/test_order_confirmation.py

from decimal import Decimal

import pytest

from apps.sales.constants import ApprovalStatus, SalesOrderStatus
from apps.sales.exceptions import CustomerCreditExceeded, OrderApprovalRequired, SalesConflict
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.tests.factories.customer import CustomerFactory
from apps.sales.tests.factories.sales_order import SalesOrderFactory
from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory


@pytest.mark.django_db
def test_confirm_draft_order(sales_actor, sales_order):
    SalesOrderLineFactory(order=sales_order, quantity_ordered=1, unit_price=10)
    confirmed = OrderConfirmationService.confirm(actor=sales_actor, order=sales_order, skip_availability=True)
    assert confirmed.status == SalesOrderStatus.CONFIRMED
    assert confirmed.confirmed_at is not None


@pytest.mark.django_db
def test_confirm_rejects_cancelled(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.CANCELLED)
    with pytest.raises(Exception):
        OrderConfirmationService.confirm(actor=sales_actor, order=order, skip_availability=True)


@pytest.mark.django_db
def test_confirm_rejects_blacklisted_customer(sales_actor, sales_tenant):
    from apps.sales.constants import CustomerStatus
    customer = CustomerFactory(tenant=sales_tenant, status=CustomerStatus.BLACKLISTED)
    order = SalesOrderFactory(tenant=sales_tenant, customer=customer, status=SalesOrderStatus.DRAFT)
    SalesOrderLineFactory(order=order, quantity_ordered=1, unit_price=10)
    from apps.sales.exceptions import CustomerBlacklisted
    with pytest.raises(CustomerBlacklisted):
        OrderConfirmationService.confirm(actor=sales_actor, order=order, skip_availability=True)


@pytest.mark.django_db
def test_confirm_rejects_credit_limit_exceeded(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant, credit_limit=Decimal("100"), credit_used=Decimal("50"))
    order = SalesOrderFactory(tenant=sales_tenant, customer=customer, status=SalesOrderStatus.DRAFT, total_amount=Decimal("100"))
    SalesOrderLineFactory(order=order, quantity_ordered=1, unit_price=Decimal("100"))
    with pytest.raises(CustomerCreditExceeded):
        OrderConfirmationService.confirm(actor=sales_actor, order=order, skip_availability=True)


@pytest.mark.django_db
def test_confirm_requires_approval_above_threshold(sales_actor, sales_tenant):
    sales_actor = _with_policy(sales_actor, "approval_threshold", {"value": "50"})
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.DRAFT, total_amount=Decimal("100"))
    SalesOrderLineFactory(order=order, quantity_ordered=1, unit_price=Decimal("100"))
    with pytest.raises(OrderApprovalRequired):
        OrderConfirmationService.confirm(actor=sales_actor, order=order, skip_availability=True)


@pytest.mark.django_db
def test_validate_confirmation_readiness_rejects_empty_order(sales_actor, sales_tenant):
    order = SalesOrderFactory(tenant=sales_tenant, status=SalesOrderStatus.DRAFT)
    from apps.sales.exceptions import SalesValidationError
    with pytest.raises(SalesValidationError):
        OrderConfirmationService.validate_confirmation_readiness(actor=sales_actor, order=order)


def _with_policy(actor, key, value):
    from dataclasses import replace
    snapshot = dict(getattr(actor, "sales_policy_snapshot", {}) or {})
    snapshot[key] = value
    return replace(actor, sales_policy_snapshot=snapshot)