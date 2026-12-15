# apps/reporting/services/snapshot/daily_procurement_aggregate.py
from datetime import timedelta

from django.db import transaction

from apps.reporting.models import DailyProcurementAggregate
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import procurement as procurement_data
from apps.reporting.services.snapshot._upsert import upsert_rows

__all__ = ["build_for_date", "upsert_for_tenant", "build_range", "latest_for_scope", "delete_for_date"]


def _aggregate_rows(scope, snapshot_date):
    rows = []
    orders = procurement_data.get_purchase_orders(scope, status=None)
    buckets = {}
    for order in orders:
        created = getattr(order, "created_at", None)
        if created is None or created.date() != snapshot_date:
            continue
        key = (getattr(order, "destination_warehouse_id", None), getattr(order, "supplier_id", None), getattr(order, "status", None))
        bucket = buckets.setdefault(key, {
            "order_count": 0, "line_count": 0,
            "quantity_ordered": 0, "quantity_received": 0, "quantity_outstanding": 0,
            "total_value": 0, "currency": "",
        })
        bucket["order_count"] += 1
        bucket["total_value"] += getattr(order, "total_amount", 0) or 0
        bucket["currency"] = getattr(order, "currency", "") or bucket["currency"]
    lines = procurement_data.get_purchase_order_lines(scope)
    for line in lines:
        order = getattr(line, "purchase_order", None)
        if order is None or getattr(order, "created_at", None) is None or order.created_at.date() != snapshot_date:
            continue
        key = (getattr(order, "destination_warehouse_id", None), getattr(order, "supplier_id", None), getattr(order, "status", None))
        bucket = buckets.setdefault(key, {
            "order_count": 0, "line_count": 0,
            "quantity_ordered": 0, "quantity_received": 0, "quantity_outstanding": 0,
            "total_value": 0, "currency": "",
        })
        bucket["line_count"] += 1
        bucket["quantity_ordered"] += getattr(line, "quantity", 0) or 0
        bucket["quantity_received"] += getattr(line, "received_quantity", 0) or 0
        bucket["quantity_outstanding"] += max((getattr(line, "quantity", 0) or 0) - (getattr(line, "received_quantity", 0) or 0), 0)
    for (warehouse_id, supplier_id, status), bucket in buckets.items():
        rows.append({
            "tenant_id": scope.tenant_id,
            "warehouse_id": warehouse_id,
            "supplier_id": supplier_id,
            "product_id": None,
            "snapshot_date": snapshot_date,
            "granularity": "daily",
            "kind": "procurement",
            "status": status or "",
            "order_count": bucket["order_count"],
            "line_count": bucket["line_count"],
            "quantity_ordered": bucket["quantity_ordered"],
            "quantity_received": bucket["quantity_received"],
            "quantity_outstanding": bucket["quantity_outstanding"],
            "total_value": bucket["total_value"] or None,
            "currency": bucket["currency"],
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
        DailyProcurementAggregate,
        rows,
        unique_fields=["tenant", "warehouse", "supplier", "product", "status", "snapshot_date", "granularity"],
        update_fields={
            "order_count", "line_count", "quantity_ordered", "quantity_received",
            "quantity_outstanding", "total_value", "currency", "metadata", "updated_at",
        },
    )
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_created",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "procurement", "rows": len(rows)},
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
    return DailyProcurementAggregate.objects.for_scope(scope).ordered_for_read().order_by("-snapshot_date", "warehouse_id", "supplier_id", "id")


def delete_for_date(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    qs = DailyProcurementAggregate.objects.for_scope(scope).for_snapshot_date(snapshot_date)
    count = qs.count()
    qs.delete()
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_deleted",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "procurement", "rows": count},
    )
    return count