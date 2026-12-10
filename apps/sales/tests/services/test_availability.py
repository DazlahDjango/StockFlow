# apps/sales/tests/services/test_availability.py

from decimal import Decimal

import pytest

from apps.sales.exceptions import InsufficientAvailability, PolicyNotAllowed
from apps.sales.services.availability.availability_checker import AvailabilityChecker
from apps.sales.services.availability.availability_policy import AvailabilityPolicyService


@pytest.mark.django_db
def test_policy_default_backorder_disabled(sales_actor):
    assert AvailabilityPolicyService.allow_backorder(sales_actor) is False


@pytest.mark.django_db
def test_policy_custom_backorder(sales_actor):
    from dataclasses import replace
    actor = replace(sales_actor, sales_policy_snapshot={"allow_backorder": True})
    assert AvailabilityPolicyService.allow_backorder(actor) is True


@pytest.mark.django_db
def test_assert_backorder_allowed_raises_when_disabled(sales_actor):
    with pytest.raises(PolicyNotAllowed):
        AvailabilityPolicyService.assert_backorder_allowed(sales_actor)


@pytest.mark.django_db
def test_availability_query_returns_zero_when_product_id_missing(sales_actor):
    from apps.sales.services.availability.availability_query import AvailabilityQueryService
    result = AvailabilityQueryService.get_product_availability(actor=sales_actor, product_id=None)
    assert result["available_quantity"] == Decimal("0")


@pytest.mark.django_db
def test_availability_checker_without_product_id(sales_actor):
    checker = AvailabilityChecker(actor=sales_actor)
    result = checker.check_product(product_id=None, requested_quantity=5)
    assert result["available"] is False
    assert result["shortfall"] == Decimal("5")


@pytest.mark.django_db
def test_availability_checker_backorder_allowed(sales_actor):
    from dataclasses import replace
    actor = replace(sales_actor, sales_policy_snapshot={"allow_backorder": True})
    checker = AvailabilityChecker(actor=actor)
    result = checker.check_product(product_id=None, requested_quantity=5, allow_backorder=True)
    assert result["backorder_permitted"] is True