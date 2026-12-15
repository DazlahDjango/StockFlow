# apps/reporting/tests/services/conftest.py
import pytest

from apps.reporting.tests.factories import providers as fake_providers

__all__ = []


def _swap(monkeypatch, module, fake):
    for name in dir(fake):
        if name.startswith("_"):
            continue
        value = getattr(fake, name)
        if callable(value):
            monkeypatch.setattr(module, name, value, raising=False)


@pytest.fixture(autouse=True)
def patch_data_providers(monkeypatch):
    from apps.reporting.services.data import (
        accounts,
        catalog,
        inventory,
        procurement,
        reporting,
        sales,
        suppliers,
        tenants,
        warehouse,
    )
    _swap(monkeypatch, accounts, fake_providers.fake_accounts())
    _swap(monkeypatch, tenants, fake_providers.fake_tenants())
    _swap(monkeypatch, catalog, fake_providers.fake_catalog())
    _swap(monkeypatch, warehouse, fake_providers.fake_warehouse())
    _swap(monkeypatch, suppliers, fake_providers.fake_suppliers())
    _swap(monkeypatch, procurement, fake_providers.fake_procurement())
    _swap(monkeypatch, inventory, fake_providers.fake_inventory())
    _swap(monkeypatch, sales, fake_providers.fake_sales())
    _swap(monkeypatch, reporting, fake_providers.fake_reporting())
    yield


@pytest.fixture(autouse=True)
def bind_scope_actor(request):
    if "scope" not in request.fixturenames:
        yield
        return

    from apps.common.services.context import request_context

    scope = request.getfixturevalue("scope")
    with request_context(actor=scope.actor, tenant=scope.tenant):
        yield


@pytest.fixture
def override_provider(monkeypatch):
    """Test-local override: override_provider("accounts", "get_users_summary", fn)."""
    def _override(app_name, function_name, fn):
        from apps.reporting.services.data import accounts, catalog, inventory, procurement, reporting, sales, suppliers, tenants, warehouse
        module_map = {
            "accounts": accounts, "tenants": tenants, "catalog": catalog,
            "warehouse": warehouse, "suppliers": suppliers, "procurement": procurement,
            "inventory": inventory, "sales": sales, "reporting": reporting,
        }
        module = module_map[app_name]
        monkeypatch.setattr(module, function_name, fn, raising=False)
    return _override