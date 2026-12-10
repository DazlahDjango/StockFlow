# apps/warehouse/tests/test_endpoints/conftest.py

import pytest


@pytest.fixture
def warehouse_url(tenant):
    return f"/api/t/{tenant.slug}/warehouse/warehouses/"


@pytest.fixture
def location_url(tenant, warehouse):
    return f"/api/t/{tenant.slug}/warehouse/warehouses/{warehouse.pk}/locations/"


@pytest.fixture
def assignment_url(tenant, warehouse):
    return f"/api/t/{tenant.slug}/warehouse/warehouses/{warehouse.pk}/assignments/"


@pytest.fixture
def capacity_url(tenant, warehouse):
    return f"/api/t/{tenant.slug}/warehouse/warehouses/{warehouse.pk}/capacities/"


@pytest.fixture
def settings_url(tenant, warehouse):
    return f"/api/t/{tenant.slug}/warehouse/warehouses/{warehouse.pk}/settings/"