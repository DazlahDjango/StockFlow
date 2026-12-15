# apps/reporting/tests/tasks/conftest.py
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
        accounts, catalog, inventory, procurement, reporting, sales, suppliers, tenants, warehouse,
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
        monkeypatch.setattr(module_map[app_name], function_name, fn, raising=False)
    return _override


@pytest.fixture
def tenant_for_task(db):
    """Persisted active tenant with timezone, for task scope resolution."""
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="task-owner@test.local", username="task_owner", password="pw-123")
    tenant = create_tenant(actor=owner, slug="task-tenant", name="Task Tenant")
    tenant.timezone = "UTC"
    tenant.save(update_fields=["timezone"])
    return tenant


@pytest.fixture
def inactive_tenant(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="inactive-owner@test.local", username="inactive_owner", password="pw-123")
    tenant = create_tenant(actor=owner, slug="inactive-tenant", name="Inactive Tenant")
    tenant.suspend()
    return tenant


@pytest.fixture
def warehouse_for_task(tenant_for_task):
    from apps.warehouse.tests.factories import WarehouseFactory
    return WarehouseFactory(tenant=tenant_for_task)


@pytest.fixture
def product_for_task(tenant_for_task):
    from apps.catalog.tests.factories import ProductFactory
    return ProductFactory(tenant=tenant_for_task)


@pytest.fixture
def suppliers_for_task(tenant_for_task):
    from apps.suppliers.tests.factories.supplier import SupplierFactory
    return [SupplierFactory(tenant=tenant_for_task) for _ in range(2)]