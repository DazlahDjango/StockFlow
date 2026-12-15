# apps/reporting/services/snapshot/daily_warehouse_aggregate.py
from datetime import timedelta

from django.db import transaction

from apps.reporting.models import DailyWarehouseAggregate
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import inventory as inventory_data
from apps.reporting.services.data import warehouse as warehouse_data
from apps.reporting.services.snapshot._upsert import upsert_rows

__all__ = ["build_for_date", "upsert_for_tenant", "build_range", "latest_for_scope", "delete_for_date"]


def _aggregate_rows(scope, snapshot_date):
    rows = []
    warehouses = warehouse_data.get_warehouses(scope)
    balances = {b.warehouse_id: b for b in inventory_data.get_balances(scope)}
    for warehouse in warehouses:
        balance = balances.get(warehouse.id)
        rows.append({
            "tenant_id": scope.tenant_id,
            "warehouse_id": warehouse.id,
            "snapshot_date": snapshot_date,
            "granularity": "daily",
            "kind": "warehouse",
            "stock_in_quantity": getattr(balance, "stock_in_quantity", 0) if balance else 0,
            "stock_out_quantity": getattr(balance, "stock_out_quantity", 0) if balance else 0,
            "closing_quantity": getattr(balance, "quantity_on_hand", 0) if balance else 0,
            "reserved_quantity": getattr(balance, "quantity_reserved", 0) if balance else 0,
            "available_quantity": max(
                (getattr(balance, "quantity_on_hand", 0) if balance else 0) - (getattr(balance, "quantity_reserved", 0) if balance else 0),
                0,
            ),
            "inventory_value": None,
            "used_capacity": None,
            "total_capacity": None,
            "capacity_utilization_percent": None,
            "movement_count": getattr(balance, "movement_count", 0) if balance else 0,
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
        DailyWarehouseAggregate,
        rows,
        unique_fields=["tenant", "warehouse", "snapshot_date", "granularity"],
        update_fields={
            "stock_in_quantity", "stock_out_quantity", "closing_quantity",
            "reserved_quantity", "available_quantity", "inventory_value",
            "used_capacity", "total_capacity", "capacity_utilization_percent",
            "movement_count", "metadata", "updated_at",
        },
    )
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_created",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "warehouse", "rows": len(rows)},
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
    return DailyWarehouseAggregate.objects.for_scope(scope).ordered_for_read().order_by("-snapshot_date", "warehouse_id", "id")


def delete_for_date(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    qs = DailyWarehouseAggregate.objects.for_scope(scope).for_snapshot_date(snapshot_date)
    count = qs.count()
    qs.delete()
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_deleted",
        metadata={"snapshot_date": snapshot_date.isoformat(), "kind": "warehouse", "rows": count},
    )
    return count