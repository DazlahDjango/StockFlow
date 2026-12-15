# apps/reporting/tests/api/conftest.py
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


@pytest.fixture
def override_provider(monkeypatch):
    def _override(app_name, function_name, fn):
        from apps.reporting.services.data import accounts, catalog, inventory, procurement, reporting, sales, suppliers, tenants, warehouse
        module_map = {
            "accounts": accounts, "tenants": tenants, "catalog": catalog,
            "warehouse": warehouse, "suppliers": suppliers, "procurement": procurement,
            "inventory": inventory, "sales": sales, "reporting": reporting,
        }
        module_map[app_name]
        monkeypatch.setattr(module_map[app_name], function_name, fn, raising=False)
    return _override


@pytest.fixture
def tenant_client(api_client_for, tenant, owner_user):
    return api_client_for(owner_user)


@pytest.fixture
def response_data():
    def _response_data(response):
        return response.json()["data"]

    return _response_data


@pytest.fixture
def tenant_base_url(tenant):
    return f"/api/t/{tenant.slug}/reporting"


@pytest.fixture
def other_tenant_client(api_client_for, other_tenant, other_user):
    return api_client_for(other_user)


@pytest.fixture
def other_tenant_base_url(other_tenant):
    return f"/api/t/{other_tenant.slug}/reporting"