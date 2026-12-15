# apps/reporting/tests/data/test_tenants_provider.py
import pytest

from apps.reporting.services.data import tenants

__all__ = []


def test_get_tenants_summary(data_scope, data_tenant):
    result = tenants.get_tenants_summary(data_scope)
    assert result["total"] == 1


def test_get_tenants_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = tenants.get_tenants_summary(empty_scope)
    assert result["total"] == 0


def test_get_tenant_returns_scope_tenant(data_scope, data_tenant):
    result = list(tenants.get_tenant(data_scope))
    assert len(result) == 1
    assert result[0].pk == data_tenant.pk


def test_get_memberships_returns_tenant_memberships(data_scope, data_membership):
    result = list(tenants.get_memberships(data_scope))
    ids = {m.pk for m in result}
    assert data_membership.pk in ids


def test_get_memberships_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    assert list(tenants.get_memberships(empty_scope)) == []


def test_get_tenant_settings(data_scope, data_tenant):
    result = list(tenants.get_tenant_settings(data_scope))
    assert all(row.tenant_id == data_tenant.pk for row in result)