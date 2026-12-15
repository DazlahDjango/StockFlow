# apps/reporting/tests/services/snapshot/test_daily_supplier_aggregate.py
from datetime import date

from apps.reporting.models import DailySupplierAggregate
from apps.reporting.services.snapshot import daily_supplier_aggregate

__all__ = []


def test_upsert_creates_one_row_per_supplier(scope, reporting_supplier, reporting_second_supplier, override_provider):
    suppliers = [
        reporting_supplier,
        reporting_second_supplier,
    ]
    override_provider("suppliers", "get_suppliers", lambda scope, **kw: suppliers)
    count = daily_supplier_aggregate.upsert_for_tenant(scope, date(2026, 1, 15), actor=scope.actor)
    assert count == 2
    assert DailySupplierAggregate.objects.for_scope(scope).filter(snapshot_date=date(2026, 1, 15)).count() == 2


def test_upsert_empty_returns_zero(scope, override_provider):
    override_provider("suppliers", "get_suppliers", lambda scope, **kw: [])
    count = daily_supplier_aggregate.upsert_for_tenant(scope, date(2026, 1, 15), actor=scope.actor)
    assert count == 0