# apps/reporting/services/snapshot/daily_stock_snapshot.py
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Sum
from django.utils import timezone

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.services._context import current_actor, current_tenant
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import catalog as catalog_data
from apps.reporting.services.data import inventory as inventory_data
from apps.reporting.services.data import tenants as tenants_data
from apps.reporting.services.data import warehouse as warehouse_data
from apps.reporting.services.snapshot._upsert import upsert_rows

__all__ = ["SnapshotServiceError", "build_for_date", "upsert_for_tenant", "build_range", "latest_for_scope", "delete_for_date"]


class SnapshotServiceError(Exception):
    pass


def _tenant_currency(scope, tenant):
    try:
        settings = tenants_data.get_tenant_settings(scope)
        settings_obj = list(settings[:1])[0] if hasattr(settings, "__iter__") else settings.first()
        return getattr(settings_obj, "currency", "") or ""
    except Exception:
        return ""


def _snapshot_rows(scope, snapshot_date, *, actor=None):
    from apps.reporting.models import DailyStockSnapshot
    balances = inventory_data.get_balances(scope)
    currency = _tenant_currency(scope, current_tenant() or scope.tenant)
    rows = []
    for balance in balances:
        rows.append({
            "tenant_id": scope.tenant_id,
            "warehouse_id": balance.warehouse_id,
            "product_id": balance.product_id,
            "category_id": getattr(balance, "category_id", None),
            "snapshot_date": snapshot_date,
            "granularity": "daily",
            "kind": "stock",
            "opening_quantity": getattr(balance, "opening_quantity", 0) or 0,
            "stock_in_quantity": getattr(balance, "stock_in_quantity", 0) or 0,
            "stock_out_quantity": getattr(balance, "stock_out_quantity", 0) or 0,
            "closing_quantity": getattr(balance, "quantity_on_hand", 0) or 0,
            "reserved_quantity": getattr(balance, "quantity_reserved", 0) or 0,
            "available_quantity": max((getattr(balance, "quantity_on_hand", 0) or 0) - (getattr(balance, "quantity_reserved", 0) or 0), 0),
            "unit_cost": getattr(balance, "unit_cost", None),
            "inventory_value": None,
            "currency": currency,
            "source_movement_count": getattr(balance, "movement_count", 0) or 0,
            "is_reconciled": False,
            "metadata": None,
        })
    return rows


@transaction.atomic
def upsert_for_tenant(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    rows = _snapshot_rows(scope, snapshot_date, actor=actor)
    if not rows:
        return 0
    upsert_rows(
        DailyStockSnapshot,
        rows,
        unique_fields=["tenant", "warehouse", "product", "snapshot_date", "granularity"],
        update_fields={"category", "opening_quantity", "stock_in_quantity", "stock_out_quantity",
                       "closing_quantity", "reserved_quantity", "available_quantity",
                       "unit_cost", "inventory_value", "currency", "source_movement_count",
                       "metadata", "updated_at"},
    )
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_created",
        metadata={"snapshot_date": snapshot_date.isoformat(), "rows": len(rows)},
    )
    return len(rows)


def build_for_date(scope, snapshot_date, *, actor=None, system: bool = False):
    return upsert_for_tenant(scope, snapshot_date, actor=actor, system=system)


def build_range(scope, start_date, end_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if end_date < start_date:
        raise SnapshotServiceError("end_date must not be before start_date.")
    total = 0
    cursor = start_date
    while cursor <= end_date:
        total += upsert_for_tenant(scope, cursor, actor=actor, system=system)
        cursor += timedelta(days=1)
    return total


def latest_for_scope(scope):
    ReportingGuard.assert_scope(scope)
    return DailyStockSnapshot.objects.for_scope(scope).ordered_for_read().order_by("-snapshot_date", "warehouse_id", "product_id")


def delete_for_date(scope, snapshot_date, *, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    qs = DailyStockSnapshot.objects.for_scope(scope).for_snapshot_date(snapshot_date)
    count = qs.count()
    qs.delete()
    ReportingAudit.record_snapshot(
        snapshot=None,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.snapshot_deleted",
        metadata={"snapshot_date": snapshot_date.isoformat(), "rows": count},
    )
    return count