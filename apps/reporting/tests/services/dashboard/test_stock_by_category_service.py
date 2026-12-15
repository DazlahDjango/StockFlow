# apps/reporting/tests/services/dashboard/test_stock_by_category_service.py
from types import SimpleNamespace

from apps.reporting.services.dashboard import stock_by_category_service

__all__ = []


def test_stock_by_category_groups_by_category(scope, override_provider):
    product_a = SimpleNamespace(id=1, category_id=10, category=SimpleNamespace(name="Tools"))
    product_b = SimpleNamespace(id=2, category_id=10, category=SimpleNamespace(name="Tools"))
    product_c = SimpleNamespace(id=3, category_id=20, category=SimpleNamespace(name="Parts"))
    override_provider("inventory", "get_balances", lambda scope, **kw: [
        SimpleNamespace(product_id=1, quantity_on_hand=10),
        SimpleNamespace(product_id=2, quantity_on_hand=20),
        SimpleNamespace(product_id=3, quantity_on_hand=70),
    ])
    override_provider("catalog", "get_products", lambda scope, **kw: [product_a, product_b, product_c])
    data = stock_by_category_service.build(scope)
    by_name = {r["category_name"]: r for r in data["rows"]}
    assert by_name["Tools"]["quantity"] == "30.0"
    assert by_name["Parts"]["quantity"] == "70.0"
    assert data["total"] == "100.0"


def test_stock_by_category_uncategorized(scope, override_provider):
    override_provider("inventory", "get_balances", lambda scope, **kw: [SimpleNamespace(product_id=1, quantity_on_hand=5)])
    override_provider("catalog", "get_products", lambda scope, **kw: [])
    data = stock_by_category_service.build(scope)
    assert data["rows"][0]["category_name"] == "Uncategorized"


def test_stock_by_category_empty(scope, override_provider):
    override_provider("inventory", "get_balances", lambda scope, **kw: [])
    override_provider("catalog", "get_products", lambda scope, **kw: [])
    data = stock_by_category_service.build(scope)
    assert data["rows"] == []
    assert data["total"] == "0"