# apps/reporting/tests/integration/test_sales_to_reporting.py
from apps.reporting.services.detail import sales_summary_service

__all__ = []


def test_sales_order_appears_in_sales_summary(e2e_scope, e2e_tenant, e2e_owner, e2e_customer, e2e_warehouse):
    """One sales order in the DB → sales summary returns non-zero count."""
    from apps.sales.models import SalesOrder
    from decimal import Decimal
    from django.utils import timezone
    SalesOrder.objects.create(
        tenant=e2e_tenant, warehouse=e2e_warehouse, customer=e2e_customer,
        customer_name=e2e_customer.name, order_number="SO-E2E-001",
        status="confirmed", priority="normal", source="web",
        total_amount=Decimal("100.00"), total_ordered_quantity=Decimal("5"),
        total_fulfilled_quantity=Decimal("0"), total_dispatched_quantity=Decimal("0"),
        total_returned_quantity=Decimal("0"),
        approval_status="not_required", expected_dispatch_at=timezone.now(),
        created_by=e2e_owner, updated_by=e2e_owner,
    )
    data = sales_summary_service.summary(e2e_scope, days=30)
    assert data["orders"]["order_count"] >= 1


def test_customers_summary_includes_created_customer(e2e_scope, e2e_customer):
    data = sales_summary_service.summary(e2e_scope, days=30)
    assert data["customers"]["total"] >= 1