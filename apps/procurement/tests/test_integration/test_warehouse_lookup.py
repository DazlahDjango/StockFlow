import pytest

from apps.procurement.exceptions import ProcurementIntegrationError
from apps.procurement.services.integration import warehouse_lookup


pytestmark = pytest.mark.django_db


def test_get_warehouse_success(tenant, warehouse):
    resolved = warehouse_lookup.get_warehouse(tenant=tenant, warehouse_id=warehouse.pk)
    assert resolved.pk == warehouse.pk


def test_get_warehouse_missing(tenant):
    import uuid
    with pytest.raises(ProcurementIntegrationError):
        warehouse_lookup.get_warehouse(tenant=tenant, warehouse_id=uuid.uuid4())


def test_get_warehouse_requires_tenant(warehouse):
    with pytest.raises(ProcurementIntegrationError):
        warehouse_lookup.get_warehouse(tenant=None, warehouse_id=warehouse.pk)


def test_get_warehouse_isolation(tenant, other_warehouse):
    with pytest.raises(ProcurementIntegrationError):
        warehouse_lookup.get_warehouse(tenant=tenant, warehouse_id=other_warehouse.pk)


def test_assert_warehouse_tenant_ok(tenant, warehouse):
    warehouse_lookup.assert_warehouse_tenant(warehouse, tenant)


def test_assert_warehouse_tenant_cross(tenant, other_warehouse):
    with pytest.raises(ProcurementIntegrationError):
        warehouse_lookup.assert_warehouse_tenant(other_warehouse, tenant)


def test_assert_warehouse_accepts_receipts_active(warehouse):
    warehouse_lookup.assert_warehouse_accepts_receipts(warehouse)


def test_assert_warehouse_accepts_receipts_suspended(warehouse):
    warehouse.status = "suspended"
    warehouse.save(update_fields=["status"])
    with pytest.raises(ProcurementIntegrationError):
        warehouse_lookup.assert_warehouse_accepts_receipts(warehouse)


def test_assert_warehouse_accepts_receipts_archived(warehouse):
    warehouse.status = "archived"
    warehouse.save(update_fields=["status"])
    with pytest.raises(ProcurementIntegrationError):
        warehouse_lookup.assert_warehouse_accepts_receipts(warehouse)