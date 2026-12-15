# apps/reporting/tests/integration/test_snapshot_roundtrip.py
from datetime import date

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.services.snapshot import daily_stock_snapshot, snapshot_reconciliation

__all__ = []


def test_provider_to_snapshot_to_reconciliation(e2e_scope, e2e_stock_balance):
    """The full snapshot lifecycle: real balance → snapshot writer → reconciliation agrees."""
    day = date(2026, 1, 15)
    count = daily_stock_snapshot.upsert_for_tenant(e2e_scope, day, actor=e2e_scope.actor)
    assert count >= 1
    rows = DailyStockSnapshot.objects.for_scope(e2e_scope).filter(snapshot_date=day)
    assert rows.count() >= 1
    balance_row = rows.filter(product_id=e2e_stock_balance.product_id).first()
    assert balance_row is not None
    assert balance_row.closing_quantity == 100
    reconcile = snapshot_reconciliation.reconcile_for_date(e2e_scope, day, actor=e2e_scope.actor)
    assert reconcile["reconciled"] >= 1
    assert reconcile["drifted"] == 0


def test_snapshot_reading_back_via_reporting_provider(e2e_scope, e2e_stock_balance):
    """After writing a snapshot, the reporting self-provider reads it back."""
    from apps.reporting.services.data import reporting as reporting_data
    day = date(2026, 1, 15)
    daily_stock_snapshot.upsert_for_tenant(e2e_scope, day, actor=e2e_scope.actor)
    rows = list(reporting_data.get_daily_stock_snapshots(e2e_scope))
    assert len(rows) >= 1