# apps/reporting/tests/data/test_sales_provider.py
import pytest

from apps.reporting.services.data import sales

__all__ = []


def test_get_orders_summary(data_scope):
    result = sales.get_orders_summary(data_scope, days=30)
    assert "order_count" in result
    assert "by_status" in result
    assert "total_amount" in result


def test_get_orders_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = sales.get_orders_summary(empty_scope, days=30)
    assert result["order_count"] == 0


def test_get_customers_returns_only_own_tenant(data_scope, data_sales_customer):
    result = list(sales.get_customers(data_scope))
    ids = {c.pk for c in result}
    assert data_sales_customer.pk in ids


def test_get_customers_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(sales.get_customers(empty_scope)) == []


def test_get_customers_summary(data_scope, data_sales_customer):
    result = sales.get_customers_summary(data_scope, days=30)
    assert result["total"] >= 1


def test_get_reservations_summary_shape(data_scope):
    result = sales.get_reservations_summary(data_scope, days=30)
    assert "total" in result
    assert "active" in result
    assert "total_reserved" in result


def test_get_availability_summary_shape(data_scope, data_stock_balance):
    result = sales.get_availability_summary(data_scope)
    assert "total_balances" in result
    assert "total_on_hand" in result
    assert "out_of_stock_count" in result