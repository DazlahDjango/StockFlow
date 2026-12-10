import pytest

from apps.procurement.exceptions import ProcurementIntegrationError
from apps.procurement.services.integration import supplier_lookup


pytestmark = pytest.mark.django_db


def test_get_supplier_success(tenant, supplier):
    resolved = supplier_lookup.get_supplier(tenant=tenant, supplier_id=supplier.pk)
    assert resolved.pk == supplier.pk


def test_get_supplier_missing(tenant):
    import uuid
    with pytest.raises(ProcurementIntegrationError):
        supplier_lookup.get_supplier(tenant=tenant, supplier_id=uuid.uuid4())


def test_get_supplier_requires_tenant(supplier):
    with pytest.raises(ProcurementIntegrationError):
        supplier_lookup.get_supplier(tenant=None, supplier_id=supplier.pk)


def test_get_supplier_isolation(tenant, other_supplier):
    with pytest.raises(ProcurementIntegrationError):
        supplier_lookup.get_supplier(tenant=tenant, supplier_id=other_supplier.pk)


def test_assert_supplier_tenant_ok(tenant, supplier):
    supplier_lookup.assert_supplier_tenant(supplier, tenant)


def test_assert_supplier_tenant_cross(tenant, other_supplier):
    with pytest.raises(ProcurementIntegrationError):
        supplier_lookup.assert_supplier_tenant(other_supplier, tenant)


def test_assert_supplier_active_ok(supplier):
    supplier_lookup.assert_supplier_active(supplier)


def test_assert_supplier_active_inactive(supplier):
    supplier.status = "inactive"
    supplier.save(update_fields=["status"])
    with pytest.raises(ProcurementIntegrationError):
        supplier_lookup.assert_supplier_active(supplier)


def test_assert_supplier_active_archived(supplier):
    supplier.status = "archived"
    supplier.save(update_fields=["status"])
    with pytest.raises(ProcurementIntegrationError):
        supplier_lookup.assert_supplier_active(supplier)