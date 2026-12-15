# apps/reporting/tests/data/test_catalog_provider.py
import pytest

from apps.reporting.services.data import catalog

__all__ = []


def test_get_products_returns_only_own_tenant(data_scope, data_product, data_other_product):
    result = list(catalog.get_products(data_scope))
    ids = {p.pk for p in result}
    assert data_product.pk in ids
    assert data_other_product.pk not in ids


def test_get_products_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(catalog.get_products(empty_scope)) == []


def test_get_products_summary(data_scope, data_product):
    result = catalog.get_products_summary(data_scope)
    assert result["total"] >= 1
    assert result["stock_tracked"] >= 1


def test_get_products_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = catalog.get_products_summary(empty_scope)
    assert result["total"] == 0


def test_get_products_by_category_groups(data_scope, data_product, data_category):
    result = catalog.get_products_by_category(data_scope)
    assert isinstance(result, list)
    assert any(row["category_id"] == data_category.pk for row in result)


def test_get_categories(data_scope, data_category):
    result = list(catalog.get_categories(data_scope))
    ids = {c.pk for c in result}
    assert data_category.pk in ids