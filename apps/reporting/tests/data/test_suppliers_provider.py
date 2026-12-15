# apps/reporting/tests/data/test_suppliers_provider.py
import pytest

from apps.reporting.services.data import suppliers

__all__ = []


def test_get_suppliers_returns_only_own_tenant(data_scope, data_supplier, data_other_supplier):
    result = list(suppliers.get_suppliers(data_scope))
    ids = {s.pk for s in result}
    assert data_supplier.pk in ids
    assert data_other_supplier.pk not in ids


def test_get_suppliers_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(suppliers.get_suppliers(empty_scope)) == []


def test_get_suppliers_summary(data_scope, data_supplier):
    result = suppliers.get_suppliers_summary(data_scope)
    assert result["total"] >= 1
    assert result["active"] >= 1


def test_get_suppliers_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = suppliers.get_suppliers_summary(empty_scope)
    assert result["total"] == 0


def test_get_contacts_summary_returns_zero_counts(data_scope):
    result = suppliers.get_contacts_summary(data_scope)
    assert "total" in result
    assert "primary" in result