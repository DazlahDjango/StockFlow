# apps/reporting/services/snapshot/snapshot_reconciliation.py
from datetime import timedelta

from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import inventory as inventory_data

__all__ = ["reconcile_for_date", "reconcile_range", "drift_report", "mark_reconciled"]


def _ledger_totals(scope):
    balances = inventory_data.get_balances(scope)
    totals = {}
    for balance in balances:
        key = (balance.warehouse_id, balance.product_id)
        totals[key] = getattr(balance, "quantity_on_hand", 0) or 0
    return totals


def reconcile_for_date(scope, snapshot_date, *, actor=None, tolerance=0, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    ledger = _ledger_totals(scope)
    snapshots = DailyStockSnapshot.objects.for_scope(scope).for_snapshot_date(snapshot_date).ordered_for_read()
    reconciled = 0
    drifted = 0
    drift_rows = []
    for snapshot in snapshots:
        key = (snapshot.warehouse_id, snapshot.product_id)
        expected = ledger.get(key, 0)
        actual = snapshot.closing_quantity or 0
        if abs(float(actual) - float(expected)) > tolerance:
            drifted += 1
            drift_rows.append({
                "snapshot_id": str(snapshot.pk),
                "warehouse_id": str(snapshot.warehouse_id),
                "product_id": str(snapshot.product_id),
                "snapshot_quantity": str(actual),
                "ledger_quantity": str(expected),
                "delta": str(float(actual) - float(expected)),
            })
            snapshot.is_reconciled = False
            snapshot.reconciled_at = None
            snapshot.metadata = {**(snapshot.metadata or {}), "reconciliation": {"drifted": True, "expected": str(expected), "actual": str(actual)}}
            snapshot.save(update_fields=["is_reconciled", "reconciled_at", "metadata", "updated_at"])
        else:
            reconciled += 1
            snapshot.is_reconciled = True
            snapshot.reconciled_at = timezone.now()
            snapshot.save(update_fields=["is_reconciled", "reconciled_at", "updated_at"])
    ReportingAudit.record(
        event_code="reporting.snapshot_reconciled" if drifted == 0 else "reporting.snapshot_reconciliation_failed",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_SNAPSHOT,
        target_id=snapshot_date.isoformat(),
        metadata={"snapshot_date": snapshot_date.isoformat(), "reconciled": reconciled, "drifted": drifted},
    )
    return {"snapshot_date": snapshot_date.isoformat(), "reconciled": reconciled, "drifted": drifted, "drift_rows": drift_rows}


def reconcile_range(scope, start_date, end_date, *, actor=None, tolerance=0, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if end_date < start_date:
        raise ValueError("end_date must not be before start_date.")
    results = []
    cursor = start_date
    while cursor <= end_date:
        results.append(reconcile_for_date(scope, cursor, actor=actor, tolerance=tolerance, system=system))
        cursor += timedelta(days=1)
    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "reconciled": sum(r["reconciled"] for r in results),
        "drifted": sum(r["drifted"] for r in results),
        "days": results,
    }


def drift_report(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    end = timezone.localdate()
    start = end - timedelta(days=days - 1)
    snapshots = DailyStockSnapshot.objects.for_scope(scope).between(start, end).filter(is_reconciled=False)
    return {
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "total": snapshots.count(),
        "drifted": list(snapshots.values("id", "snapshot_date", "warehouse_id", "product_id", "closing_quantity")[:200]),
    }


def mark_reconciled(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    updated = DailyStockSnapshot.objects.for_scope(scope).for_snapshot_date(snapshot_date).update(
        is_reconciled=True,
        reconciled_at=timezone.now(),
    )
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_reconciled",
        metadata={"snapshot_date": snapshot_date.isoformat(), "rows": updated},
    )
    return updated