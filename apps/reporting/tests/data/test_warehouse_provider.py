# apps/reporting/tests/data/test_warehouse_provider.py
import pytest

from apps.reporting.services.data import warehouse as warehouse_data

__all__ = []


def test_get_warehouses_returns_only_own_tenant(data_scope, data_warehouse, data_other_warehouse):
    result = list(warehouse_data.get_warehouses(data_scope))
    ids = {w.pk for w in result}
    assert data_warehouse.pk in ids
    assert data_other_warehouse.pk not in ids


def test_get_warehouses_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(warehouse_data.get_warehouses(empty_scope)) == []


def test_get_warehouses_summary(data_scope, data_warehouse):
    result = warehouse_data.get_warehouses_summary(data_scope)
    assert result["total"] >= 1
    assert result["active"] >= 1


def test_get_warehouses_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = warehouse_data.get_warehouses_summary(empty_scope)
    assert result["total"] == 0


def test_scope_warehouse_ids_filters(data_scope, data_warehouse, data_second_warehouse):
    scoped = data_scope.with_warehouses([data_warehouse.pk])
    result = list(warehouse_data.get_warehouses(scoped))
    ids = {w.pk for w in result}
    assert ids == {data_warehouse.pk}
    assert data_second_warehouse.pk not in ids


def test_get_warehouse_settings(data_scope, data_warehouse):
    result = list(warehouse_data.get_warehouse_settings(data_scope))
    assert any(row.warehouse_id == data_warehouse.pk for row in result)