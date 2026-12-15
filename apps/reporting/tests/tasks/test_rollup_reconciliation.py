# apps/reporting/tests/tasks/test_rollup_reconciliation.py
from datetime import date

from apps.reporting.tasks.snapshots.rollup_reconciliation import rollup_reconciliation

__all__ = []


def test_rollup_reconciliation_runs_without_error(tenant_for_task, override_provider):
    override_provider("inventory", "get_balances", lambda scope, **kw: [])
    result = rollup_reconciliation.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    assert "reconciled" in result.result
    assert "drifted" in result.result
    assert result.result["reconciled"] == 0
    assert result.result["drifted"] == 0


def test_rollup_reconciliation_detects_drift(tenant_for_task, override_provider, warehouse_for_task, product_for_task):
    """Seed a snapshot that doesn't match the ledger → one drift."""
    from types import SimpleNamespace
    from apps.reporting.tests.factories import DailyStockSnapshotFactory
    DailyStockSnapshotFactory(
        tenant=tenant_for_task, snapshot_date=date(2026, 1, 15),
        closing_quantity=10, warehouse=warehouse_for_task, product=product_for_task,
    )
    override_provider("inventory", "get_balances", lambda scope, **kw: [
        SimpleNamespace(warehouse_id=warehouse_for_task.pk, product_id=product_for_task.pk, quantity_on_hand=20),
    ])
    result = rollup_reconciliation.apply(args=(str(tenant_for_task.pk), "2026-01-15", "2026-01-15"))
    assert result.result["drifted"] >= 1