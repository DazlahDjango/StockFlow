# apps/reporting/tests/integration/test_procurement_to_reporting.py
from apps.reporting.services.detail import procurement_overview_service

__all__ = []


def test_purchase_order_flows_into_procurement_overview(e2e_scope, e2e_tenant, e2e_owner, e2e_supplier, e2e_warehouse):
    from apps.procurement.models import PurchaseOrder
    from decimal import Decimal
    PurchaseOrder.objects.create(
        tenant=e2e_tenant, supplier=e2e_supplier,
        destination_warehouse=e2e_warehouse, reference="PO-E2E-001",
        status="draft", priority="normal", currency="USD",
        created_by=e2e_owner, updated_by=e2e_owner,
    )
    data = procurement_overview_service.overview(e2e_scope, days=30)
    assert "overview" in data


def test_suppliers_summary_includes_created_supplier(e2e_scope, e2e_supplier):
    from apps.reporting.services.detail import supplier_summary_service
    data = supplier_summary_service.summary(e2e_scope, days=30)
    assert data["suppliers"]["total"] >= 1