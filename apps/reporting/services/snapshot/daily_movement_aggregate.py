# apps/reporting/services/snapshot/daily_movement_aggregate.py
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.reporting.models import DailyMovementAggregate
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import inventory as inventory_data
from apps.reporting.services.snapshot._upsert import upsert_rows

__all__ = ["build_for_date", "upsert_for_tenant", "build_range", "latest_for_scope", "delete_for_date"]


def _aggregate_rows(scope, snapshot_date):
    rows = []
    movements = inventory_data.get_movements(scope)
    start = snapshot_date
    end = snapshot_date + timedelta(days=1)
    buckets = {}
    for mv in movements:
        if getattr(mv, "occurred_at", None) is None:
            continue
        day = mv.occurred_at.date()
        if day != snapshot_date:
            continue
        key = (mv.warehouse_id, mv.product_id, getattr(mv, "reason_id", None))
        bucket = buckets.setdefault(key, {"stock_in": 0, "stock_out": 0, "net": 0, "count": 0})
        qty = getattr(mv, "quantity", 0) or 0
        direction = getattr(mv, "direction", "")
        if direction == "in":
            bucket["stock_in"] += qty
            bucket["net"] += qty
        elif direction == "out":
            bucket["stock_out"] += qty
            bucket["net"] -= qty
        bucket["count"] += 1
    for (warehouse_id, product_id, reason_id), bucket in buckets.items():
        rows.append({
            "tenant_id": scope.tenant_id,
            "warehouse_id": warehouse_id,
            "product_id": product_id,
            "reason_id": reason_id,
            "snapshot_date": snapshot_date,
            "granularity": "daily",
            "kind": "movement",
            "stock_in": bucket["stock_in"],
            "stock_out": bucket["stock_out"],
            "net_change": bucket["net"],
            "movement_count": bucket["count"],
            "currency": "",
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
        DailyMovementAggregate,
        rows,
        unique_fields=["tenant", "warehouse", "product", "reason", "snapshot_date", "granularity"],
        update_fields={"stock_in", "stock_out", "net_change", "movement_count", "metadata", "updated_at"},
    )
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_created",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "movement", "rows": len(rows)},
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
    return DailyMovementAggregate.objects.for_scope(scope).ordered_for_read().order_by("-snapshot_date", "warehouse_id", "product_id")


def delete_for_date(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    qs = DailyMovementAggregate.objects.for_scope(scope).for_snapshot_date(snapshot_date)
    count = qs.count()
    qs.delete()
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_deleted",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "movement", "rows": count},
    )
    return count