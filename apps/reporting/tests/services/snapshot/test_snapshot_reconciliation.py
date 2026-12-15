# apps/reporting/tests/services/snapshot/test_snapshot_reconciliation.py
from datetime import date

import pytest

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.services.snapshot import snapshot_reconciliation
from apps.reporting.tests.factories import DailyStockSnapshotFactory

__all__ = []


def test_reconcile_no_drift_marks_rows_reconciled(
    scope, tenant, reporting_warehouse, reporting_product, override_provider
):
    today = date(2026, 1, 15)
    snapshot = DailyStockSnapshotFactory(
        tenant=tenant, snapshot_date=today, closing_quantity=10,
        warehouse=reporting_warehouse, product=reporting_product,
    )
    from types import SimpleNamespace
    override_provider("inventory", "get_balances", lambda scope, **kw: [
        SimpleNamespace(warehouse_id=reporting_warehouse.pk, product_id=reporting_product.pk, quantity_on_hand=10),
    ])
    result = snapshot_reconciliation.reconcile_for_date(scope, today, actor=scope.actor)
    assert result["reconciled"] == 1
    assert result["drifted"] == 0
    snapshot.refresh_from_db()
    assert snapshot.is_reconciled is True


def test_reconcile_drift_detected(scope, tenant, reporting_warehouse, reporting_product, override_provider):
    today = date(2026, 1, 15)
    snapshot = DailyStockSnapshotFactory(
        tenant=tenant, snapshot_date=today, closing_quantity=10,
        warehouse=reporting_warehouse, product=reporting_product,
    )
    from types import SimpleNamespace
    override_provider("inventory", "get_balances", lambda scope, **kw: [
        SimpleNamespace(warehouse_id=reporting_warehouse.pk, product_id=reporting_product.pk, quantity_on_hand=15),
    ])
    result = snapshot_reconciliation.reconcile_for_date(scope, today, actor=scope.actor)
    assert result["reconciled"] == 0
    assert result["drifted"] == 1
    assert len(result["drift_rows"]) == 1
    snapshot.refresh_from_db()
    assert snapshot.is_reconciled is False


def test_reconcile_range_aggregates(scope, tenant, reporting_warehouse, reporting_product, override_provider):
    dates = [date(2026, 1, 13), date(2026, 1, 14), date(2026, 1, 15)]
    for d in dates:
        DailyStockSnapshotFactory(
            tenant=tenant, snapshot_date=d, closing_quantity=5,
            warehouse=reporting_warehouse, product=reporting_product,
        )
    from types import SimpleNamespace
    override_provider("inventory", "get_balances", lambda scope, **kw: [
        SimpleNamespace(warehouse_id=reporting_warehouse.pk, product_id=reporting_product.pk, quantity_on_hand=5),
    ])
    result = snapshot_reconciliation.reconcile_range(scope, dates[0], dates[2], actor=scope.actor)
    assert result["reconciled"] == 3
    assert result["drifted"] == 0
    assert len(result["days"]) == 3


def test_reconcile_range_inverted_dates_raises(scope):
    with pytest.raises(Exception):
        snapshot_reconciliation.reconcile_range(scope, date(2026, 1, 15), date(2026, 1, 1), actor=scope.actor)


def test_drift_report_counts_unreconciled(scope, tenant, reporting_warehouse, reporting_product, reporting_second_product):
    from django.utils import timezone

    today = timezone.localdate()
    DailyStockSnapshotFactory(
        tenant=tenant, warehouse=reporting_warehouse, product=reporting_product,
        snapshot_date=today, is_reconciled=False,
    )
    DailyStockSnapshotFactory(
        tenant=tenant, warehouse=reporting_warehouse, product=reporting_second_product,
        snapshot_date=today, is_reconciled=True,
    )
    report = snapshot_reconciliation.drift_report(scope, days=1)
    assert report["total"] >= 1