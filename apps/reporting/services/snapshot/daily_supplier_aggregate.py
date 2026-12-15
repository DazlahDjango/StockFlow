# apps/reporting/services/snapshot/daily_supplier_aggregate.py
from datetime import timedelta

from django.db import transaction

from apps.reporting.models import DailySupplierAggregate
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import procurement as procurement_data
from apps.reporting.services.data import suppliers as suppliers_data
from apps.reporting.services.snapshot._upsert import upsert_rows

__all__ = ["build_for_date", "upsert_for_tenant", "build_range", "latest_for_scope", "delete_for_date"]


def _aggregate_rows(scope, snapshot_date):
    rows = []
    suppliers = suppliers_data.get_suppliers(scope)
    for supplier in suppliers:
        rows.append({
            "tenant_id": scope.tenant_id,
            "supplier_id": supplier.id,
            "snapshot_date": snapshot_date,
            "granularity": "daily",
            "kind": "supplier",
            "order_count": 0,
            "total_ordered_quantity": 0,
            "total_received_quantity": 0,
            "total_spend": None,
            "average_lead_time_days": None,
            "on_time_receipt_count": 0,
            "late_receipt_count": 0,
            "expiring_document_count": 0,
            "currency": getattr(supplier, "currency", "") or "",
            "is_reconciled": False,
            "metadata": None,
        })
    return rows


@transaction.atomic
def upsert_for_tenant(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    rows = _aggregate_rows(scope, snapshot_date)
    if not rows:
        return 0
    upsert_rows(
        DailySupplierAggregate,
        rows,
        unique_fields=["tenant", "supplier", "snapshot_date", "granularity"],
        update_fields={
            "order_count", "total_ordered_quantity", "total_received_quantity",
            "total_spend", "average_lead_time_days", "on_time_receipt_count",
            "late_receipt_count", "expiring_document_count", "currency", "metadata", "updated_at",
        },
    )
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_created",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "supplier", "rows": len(rows)},
    )
    return len(rows)


def build_for_date(scope, snapshot_date, *, actor=None, system: bool = False):
    return upsert_for_tenant(scope, snapshot_date, actor=actor, system=system)


def build_range(scope, start_date, end_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if end_date < start_date:
        raise ValueError("end_date must not be before start_date.")
    total = 0
    cursor = start_date
    while cursor <= end_date:
        total += upsert_for_tenant(scope, cursor, actor=actor, system=system)
        cursor += timedelta(days=1)
    return total


def latest_for_scope(scope):
    ReportingGuard.assert_scope(scope)
    return DailySupplierAggregate.objects.for_scope(scope).ordered_for_read().order_by("-snapshot_date", "supplier_id", "id")


def delete_for_date(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    qs = DailySupplierAggregate.objects.for_scope(scope).for_snapshot_date(snapshot_date)
    count = qs.count()
    qs.delete()
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_deleted",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "supplier", "rows": count},
    )
    return count