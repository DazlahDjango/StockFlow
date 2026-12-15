# apps/reporting/tests/tasks/test_rollup_daily_suppliers.py
from datetime import date

from apps.reporting.models import DailySupplierAggregate
from apps.reporting.tasks.snapshots.rollup_daily_suppliers import rollup_daily_suppliers

__all__ = []


def test_rollup_daily_suppliers_creates_rows(tenant_for_task, override_provider, suppliers_for_task):
    from types import SimpleNamespace
    override_provider("suppliers", "get_suppliers", lambda scope, **kw: [
        SimpleNamespace(id=supplier.pk, currency=supplier.currency)
        for supplier in suppliers_for_task
    ])
    result = rollup_daily_suppliers.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    assert result.result["rows"] == 2
    assert DailySupplierAggregate.objects.filter(tenant=tenant_for_task, snapshot_date=date(2026, 1, 15)).count() == 2