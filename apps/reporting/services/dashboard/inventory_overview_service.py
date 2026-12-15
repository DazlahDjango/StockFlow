# apps/reporting/services/dashboard/inventory_overview_service.py
from datetime import date

from django.db.models import QuerySet

from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import inventory as inventory_data
from apps.reporting.services.data import reporting as reporting_data

__all__ = ["build"]


def build(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    snapshots = reporting_data.get_daily_stock_snapshots(scope)
    if isinstance(snapshots, QuerySet):
        rows = list(snapshots.order_by("snapshot_date", "warehouse_id", "product_id")[:2000])
    elif callable(getattr(snapshots, "count", None)) and callable(getattr(snapshots, "order_by", None)):
        rows = (
            list(snapshots.order_by("snapshot_date", "warehouse_id", "product_id")[:2000])
            if snapshots.count()
            else []
        )
    else:
        rows = sorted(
            list(snapshots),
            key=lambda snapshot: (
                getattr(snapshot, "snapshot_date", None) or date.min,
                str(getattr(snapshot, "warehouse_id", "")),
                str(getattr(snapshot, "product_id", "")),
            ),
        )[:2000]
    if rows:
        series = []
        for snap in rows:
            series.append({
                "date": snap.snapshot_date.isoformat() if snap.snapshot_date else None,
                "warehouse_id": str(snap.warehouse_id),
                "product_id": str(snap.product_id),
                "opening": str(snap.opening_quantity),
                "stock_in": str(snap.stock_in_quantity),
                "stock_out": str(snap.stock_out_quantity),
                "closing": str(snap.closing_quantity),
            })
        return {"source": "snapshot", "series": series, "days": days}
    volume = inventory_data.get_movement_volume_by_day(scope, days=days)
    series = [
        {
            "date": row["bucket"].isoformat() if row.get("bucket") else None,
            "stock_in": str(row.get("inbound") or 0),
            "stock_out": str(row.get("outbound") or 0),
        }
        for row in volume
    ]
    return {"source": "live", "series": series, "days": days}