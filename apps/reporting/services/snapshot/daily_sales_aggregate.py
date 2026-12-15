# apps/reporting/services/snapshot/daily_sales_aggregate.py
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Q, Sum

from apps.reporting.models import DailySalesAggregate
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import sales as sales_data
from apps.reporting.services.snapshot._upsert import upsert_rows

__all__ = ["build_for_date", "upsert_for_tenant", "build_range", "latest_for_scope", "delete_for_date"]


def _aggregate_rows(scope, snapshot_date):
    rows = []
    orders = sales_data.get_orders(scope, days=None)
    start = snapshot_date
    end = snapshot_date + timedelta(days=1)
    buckets = {}
    for order in orders:
        created = getattr(order, "created_at", None)
        if created is None:
            continue
        day = created.date()
        if day != snapshot_date:
            continue
        key = (order.warehouse_id, getattr(order, "customer_id", None), getattr(order, "status", None))
        bucket = buckets.setdefault(key, {
            "order_count": 0, "line_count": 0,
            "quantity_ordered": 0, "quantity_reserved": 0, "quantity_fulfilled": 0,
            "quantity_dispatched": 0, "quantity_returned": 0,
            "gross_value": 0, "currency": "",
        })
        bucket["order_count"] += 1
        bucket["quantity_ordered"] += getattr(order, "total_ordered_quantity", 0) or 0
        bucket["quantity_reserved"] += getattr(order, "total_reserved_quantity", 0) or 0
        bucket["quantity_fulfilled"] += getattr(order, "total_fulfilled_quantity", 0) or 0
        bucket["quantity_dispatched"] += getattr(order, "total_dispatched_quantity", 0) or 0
        bucket["quantity_returned"] += getattr(order, "total_returned_quantity", 0) or 0
        bucket["gross_value"] += getattr(order, "total_amount", 0) or 0
        bucket["currency"] = getattr(order, "currency", "") or bucket["currency"]
    for (warehouse_id, customer_id, status), bucket in buckets.items():
        rows.append({
            "tenant_id": scope.tenant_id,
            "warehouse_id": warehouse_id,
            "customer_id": customer_id,
            "product_id": None,
            "snapshot_date": snapshot_date,
            "granularity": "daily",
            "kind": "sales",
            "status": status or "",
            "order_count": bucket["order_count"],
            "line_count": bucket["line_count"],
            "quantity_ordered": bucket["quantity_ordered"],
            "quantity_reserved": bucket["quantity_reserved"],
            "quantity_fulfilled": bucket["quantity_fulfilled"],
            "quantity_dispatched": bucket["quantity_dispatched"],
            "quantity_returned": bucket["quantity_returned"],
            "gross_value": bucket["gross_value"] or None,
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
        DailySalesAggregate,
        rows,
        unique_fields=["tenant", "warehouse", "customer", "product", "status", "snapshot_date", "granularity"],
        update_fields={
            "order_count", "line_count", "quantity_ordered", "quantity_reserved",
            "quantity_fulfilled", "quantity_dispatched", "quantity_returned",
            "gross_value", "currency", "metadata", "updated_at",
        },
    )
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_created",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "sales", "rows": len(rows)},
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
    return DailySalesAggregate.objects.for_scope(scope).ordered_for_read().order_by("-snapshot_date", "warehouse_id", "customer_id", "id")


def delete_for_date(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    qs = DailySalesAggregate.objects.for_scope(scope).for_snapshot_date(snapshot_date)
    count = qs.count()
    qs.delete()
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_deleted",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "sales", "rows": count},
    )
    return count