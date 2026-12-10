# apps/suppliers/tests/integration/test_reporting_supplier_reference.py

from apps.suppliers.constants import SupplierStatus
from apps.suppliers.services.references import supplier_metrics, suppliers_for_reporting

__all__ = [
    "test_suppliers_for_reporting_returns_tenant_scoped_queryset",
    "test_suppliers_for_reporting_excludes_other_tenants",
    "test_supplier_metrics_returns_expected_keys",
    "test_supplier_metrics_active_count",
    "test_supplier_metrics_blocked_count",
]


def test_suppliers_for_reporting_returns_tenant_scoped_queryset(tenant, supplier):
    qs = suppliers_for_reporting(tenant=tenant)
    assert supplier.pk in {s.pk for s in qs}


def test_suppliers_for_reporting_excludes_other_tenants(tenant, other_supplier, supplier):
    qs = suppliers_for_reporting(tenant=tenant)
    ids = {s.pk for s in qs}
    assert supplier.pk in ids
    assert other_supplier.pk not in ids


def test_supplier_metrics_returns_expected_keys(tenant, supplier):
    metrics = supplier_metrics(tenant=tenant)
    for key in ("total", "active", "blocked", "archived", "preferred"):
        assert key in metrics


def test_supplier_metrics_active_count(tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    metrics = supplier_metrics(tenant=tenant)
    assert metrics["active"] >= 1


def test_supplier_metrics_blocked_count(tenant, supplier):
    supplier.status = SupplierStatus.BLOCKED
    supplier.is_blocked_for_procurement = True
    supplier.save()
    metrics = supplier_metrics(tenant=tenant)
    assert metrics["blocked"] >= 1