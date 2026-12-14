# apps/reporting/services/data/reporting.py
from apps.reporting.models import (
    ActivityFeedEntry,
    AuditActivityEntry,
    DailyMovementAggregate,
    DailyProcurementAggregate,
    DailySalesAggregate,
    DailyStockSnapshot,
    DailySupplierAggregate,
    DailyWarehouseAggregate,
    MovementAggregate,
    ProcurementAggregate,
    ReportExportJob,
    ReportRun,
    SalesAggregate,
    SavedReportDefinition,
    StockAggregate,
    SupplierAggregate,
    WarehouseAggregate,
)
from apps.reporting.services.data._common import date_bounds, tenant_or_none

__all__ = [
    "get_daily_stock_snapshots",
    "get_daily_movement_aggregates",
    "get_daily_sales_aggregates",
    "get_daily_procurement_aggregates",
    "get_daily_supplier_aggregates",
    "get_daily_warehouse_aggregates",
    "get_stock_aggregates",
    "get_movement_aggregates",
    "get_sales_aggregates",
    "get_procurement_aggregates",
    "get_supplier_aggregates",
    "get_warehouse_aggregates",
    "get_activity_feed_entries",
    "get_audit_activity_entries",
    "get_export_jobs",
    "get_saved_report_definitions",
    "get_report_runs",
]


def _scope_qs(model, scope, warehouse_field="warehouse_id"):
    tenant = tenant_or_none(scope)
    if tenant is None:
        return model.objects.none()
    qs = model.objects.for_tenant(tenant).alive()
    ids = getattr(scope, "warehouse_ids", None)
    if ids is not None:
        if not ids:
            return qs.none()
        field_names = {f.name for f in model._meta.get_fields()}
        if "warehouse" in field_names and warehouse_field:
            qs = qs.filter(**{f"{warehouse_field}__in": list(ids)})
    return qs


def get_daily_stock_snapshots(scope, *, warehouse_id=None, product_id=None):
    qs = _scope_qs(DailyStockSnapshot, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if product_id: qs = qs.filter(product_id=product_id)
    return qs.order_by("-snapshot_date", "warehouse_id", "product_id", "id")


def get_daily_movement_aggregates(scope, *, warehouse_id=None, product_id=None):
    qs = _scope_qs(DailyMovementAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if product_id: qs = qs.filter(product_id=product_id)
    return qs.order_by("-snapshot_date", "warehouse_id", "product_id", "id")


def get_daily_sales_aggregates(scope, *, warehouse_id=None, customer_id=None):
    qs = _scope_qs(DailySalesAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if customer_id: qs = qs.filter(customer_id=customer_id)
    return qs.order_by("-snapshot_date", "warehouse_id", "customer_id", "id")


def get_daily_procurement_aggregates(scope, *, warehouse_id=None, supplier_id=None):
    qs = _scope_qs(DailyProcurementAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if supplier_id: qs = qs.filter(supplier_id=supplier_id)
    return qs.order_by("-snapshot_date", "warehouse_id", "supplier_id", "id")


def get_daily_supplier_aggregates(scope, *, supplier_id=None):
    qs = _scope_qs(DailySupplierAggregate, scope, warehouse_field=None)
    if supplier_id: qs = qs.filter(supplier_id=supplier_id)
    return qs.order_by("-snapshot_date", "supplier_id", "id")


def get_daily_warehouse_aggregates(scope, *, warehouse_id=None):
    qs = _scope_qs(DailyWarehouseAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    return qs.order_by("-snapshot_date", "warehouse_id", "id")


def get_stock_aggregates(scope, *, warehouse_id=None, product_id=None):
    qs = _scope_qs(StockAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if product_id: qs = qs.filter(product_id=product_id)
    return qs.order_by("-period_start", "warehouse_id", "product_id", "id")


def get_movement_aggregates(scope, *, warehouse_id=None, product_id=None):
    qs = _scope_qs(MovementAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if product_id: qs = qs.filter(product_id=product_id)
    return qs.order_by("-period_start", "warehouse_id", "product_id", "id")


def get_sales_aggregates(scope, *, warehouse_id=None, customer_id=None):
    qs = _scope_qs(SalesAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if customer_id: qs = qs.filter(customer_id=customer_id)
    return qs.order_by("-period_start", "warehouse_id", "customer_id", "id")


def get_procurement_aggregates(scope, *, warehouse_id=None, supplier_id=None):
    qs = _scope_qs(ProcurementAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if supplier_id: qs = qs.filter(supplier_id=supplier_id)
    return qs.order_by("-period_start", "warehouse_id", "supplier_id", "id")


def get_supplier_aggregates(scope, *, supplier_id=None):
    qs = _scope_qs(SupplierAggregate, scope, warehouse_field=None)
    if supplier_id: qs = qs.filter(supplier_id=supplier_id)
    return qs.order_by("-period_start", "supplier_id", "id")


def get_warehouse_aggregates(scope, *, warehouse_id=None):
    qs = _scope_qs(WarehouseAggregate, scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    return qs.order_by("-period_start", "warehouse_id", "id")


def get_activity_feed_entries(scope, *, source=None, days=None, limit=None):
    qs = _scope_qs(ActivityFeedEntry, scope)
    if source: qs = qs.filter(source=source)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(occurred_at__gte=start, occurred_at__lte=end)
    qs = qs.order_by("-occurred_at", "-id")
    return qs[:limit] if limit else qs


def get_audit_activity_entries(scope, *, source=None, days=None, limit=None):
    qs = _scope_qs(AuditActivityEntry, scope, warehouse_field=None)
    if source: qs = qs.filter(source=source)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(occurred_at__gte=start, occurred_at__lte=end)
    qs = qs.order_by("-occurred_at", "-id")
    return qs[:limit] if limit else qs


def get_export_jobs(scope, *, status=None):
    qs = _scope_qs(ReportExportJob, scope, warehouse_field=None)
    if status: qs = qs.filter(status=status)
    return qs.order_by("-created_at", "-id")


def get_saved_report_definitions(scope, *, report_key=None, visibility=None):
    qs = _scope_qs(SavedReportDefinition, scope, warehouse_field=None)
    if report_key: qs = qs.filter(report_key=report_key)
    if visibility: qs = qs.filter(visibility=visibility)
    return qs.order_by("-created_at", "-id")


def get_report_runs(scope, *, report_key=None, days=None):
    qs = _scope_qs(ReportRun, scope)
    if report_key: qs = qs.filter(report_key=report_key)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")