# apps/reporting/admin.py
from django.contrib import admin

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

__all__ = [
    "DailyStockSnapshotAdmin",
    "DailyMovementAggregateAdmin",
    "DailySalesAggregateAdmin",
    "DailyProcurementAggregateAdmin",
    "DailySupplierAggregateAdmin",
    "DailyWarehouseAggregateAdmin",
    "StockAggregateAdmin",
    "MovementAggregateAdmin",
    "SalesAggregateAdmin",
    "ProcurementAggregateAdmin",
    "SupplierAggregateAdmin",
    "WarehouseAggregateAdmin",
    "ActivityFeedEntryAdmin",
    "AuditActivityEntryAdmin",
    "ReportExportJobAdmin",
    "SavedReportDefinitionAdmin",
    "ReportRunAdmin",
]


class _TenantScopedAdmin(admin.ModelAdmin):
    readonly_fields = ("tenant", "created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by")
    list_filter = ("tenant", "is_deleted")
    exclude = ("created_by", "updated_by", "deleted_by")
    actions = ("soft_delete_selected", "restore_selected")

    @admin.action(description="Soft-delete selected records")
    def soft_delete_selected(self, request, queryset):
        updated = 0
        for obj in queryset:
            if not obj.is_deleted:
                obj.soft_delete(by=getattr(request, "user", None))
                updated += 1
        self.message_user(request, f"Soft-deleted {updated} record(s).")

    @admin.action(description="Restore selected records")
    def restore_selected(self, request, queryset):
        updated = 0
        for obj in queryset:
            if obj.is_deleted:
                obj.restore()
                updated += 1
        self.message_user(request, f"Restored {updated} record(s).")


@admin.register(DailyStockSnapshot)
class DailyStockSnapshotAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "snapshot_date", "warehouse", "product", "opening_quantity", "stock_in_quantity", "stock_out_quantity", "closing_quantity", "is_reconciled")
    list_filter = ("tenant", "snapshot_date", "granularity", "kind", "is_reconciled")
    search_fields = ("warehouse__name", "product__name", "product__sku")
    date_hierarchy = "snapshot_date"
    ordering = ("-snapshot_date", "warehouse_id", "product_id")


@admin.register(DailyMovementAggregate)
class DailyMovementAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "snapshot_date", "warehouse", "product", "reason", "stock_in", "stock_out", "net_change", "movement_count")
    list_filter = ("tenant", "snapshot_date", "granularity", "kind")
    search_fields = ("warehouse__name", "product__name", "reason__code")
    date_hierarchy = "snapshot_date"


@admin.register(DailySalesAggregate)
class DailySalesAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "snapshot_date", "warehouse", "customer", "status", "order_count", "quantity_ordered", "quantity_dispatched", "gross_value", "currency")
    list_filter = ("tenant", "snapshot_date", "status", "granularity")
    search_fields = ("warehouse__name", "customer__name")
    date_hierarchy = "snapshot_date"


@admin.register(DailyProcurementAggregate)
class DailyProcurementAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "snapshot_date", "warehouse", "supplier", "status", "order_count", "quantity_ordered", "quantity_received", "quantity_outstanding", "total_value")
    list_filter = ("tenant", "snapshot_date", "status", "granularity")
    search_fields = ("warehouse__name", "supplier__name")
    date_hierarchy = "snapshot_date"


@admin.register(DailySupplierAggregate)
class DailySupplierAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "snapshot_date", "supplier", "order_count", "total_ordered_quantity", "total_received_quantity", "total_spend", "expiring_document_count")
    list_filter = ("tenant", "snapshot_date", "granularity")
    search_fields = ("supplier__name",)
    date_hierarchy = "snapshot_date"


@admin.register(DailyWarehouseAggregate)
class DailyWarehouseAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "snapshot_date", "warehouse", "stock_in_quantity", "stock_out_quantity", "closing_quantity", "available_quantity", "capacity_utilization_percent")
    list_filter = ("tenant", "snapshot_date", "granularity")
    search_fields = ("warehouse__name",)
    date_hierarchy = "snapshot_date"


@admin.register(StockAggregate)
class StockAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "period_type", "period_start", "period_end", "warehouse", "product", "opening_quantity", "closing_quantity", "average_quantity")
    list_filter = ("tenant", "period_type", "kind")
    search_fields = ("warehouse__name", "product__name")
    date_hierarchy = "period_start"


@admin.register(MovementAggregate)
class MovementAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "period_type", "period_start", "period_end", "warehouse", "product", "reason", "stock_in", "stock_out", "net_change")
    list_filter = ("tenant", "period_type", "kind")
    search_fields = ("warehouse__name", "product__name", "reason__code")
    date_hierarchy = "period_start"


@admin.register(SalesAggregate)
class SalesAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "period_type", "period_start", "period_end", "warehouse", "customer", "status", "order_count", "gross_value")
    list_filter = ("tenant", "period_type", "status")
    search_fields = ("warehouse__name", "customer__name")
    date_hierarchy = "period_start"


@admin.register(ProcurementAggregate)
class ProcurementAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "period_type", "period_start", "period_end", "warehouse", "supplier", "status", "order_count", "total_value")
    list_filter = ("tenant", "period_type", "status")
    search_fields = ("warehouse__name", "supplier__name")
    date_hierarchy = "period_start"


@admin.register(SupplierAggregate)
class SupplierAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "period_type", "period_start", "period_end", "supplier", "order_count", "total_ordered_quantity", "total_received_quantity", "total_spend")
    list_filter = ("tenant", "period_type")
    search_fields = ("supplier__name",)
    date_hierarchy = "period_start"


@admin.register(WarehouseAggregate)
class WarehouseAggregateAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "period_type", "period_start", "period_end", "warehouse", "stock_in_quantity", "stock_out_quantity", "closing_quantity", "capacity_utilization_percent")
    list_filter = ("tenant", "period_type")
    search_fields = ("warehouse__name",)
    date_hierarchy = "period_start"


@admin.register(ActivityFeedEntry)
class ActivityFeedEntryAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "occurred_at", "source", "action", "target_type", "target_id", "actor", "is_read")
    list_filter = ("tenant", "source", "action", "is_read")
    search_fields = ("target_type", "target_id", "summary")
    date_hierarchy = "occurred_at"
    ordering = ("-occurred_at", "-id")


@admin.register(AuditActivityEntry)
class AuditActivityEntryAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "occurred_at", "source", "action", "target_type", "target_id", "actor", "audit_event_id")
    list_filter = ("tenant", "source", "action")
    search_fields = ("target_type", "target_id", "audit_event_id")
    date_hierarchy = "occurred_at"
    ordering = ("-occurred_at", "-id")


@admin.register(ReportExportJob)
class ReportExportJobAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "report_key", "report_name", "format", "status", "requested_by", "row_count", "file_size", "created_at", "completed_at", "expires_at")
    list_filter = ("tenant", "status", "format")
    search_fields = ("report_key", "report_name", "file_name")
    date_hierarchy = "created_at"
    readonly_fields = ("tenant", "created_at", "updated_at", "started_at", "completed_at", "file_size", "file_name", "content_type", "task_id", "idempotency_key", "deleted_at", "deleted_by")


@admin.register(SavedReportDefinition)
class SavedReportDefinitionAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "name", "report_key", "category", "visibility", "owner", "is_default", "run_count", "last_run_at", "created_at")
    list_filter = ("tenant", "visibility", "category", "is_default")
    search_fields = ("name", "report_key", "description")
    date_hierarchy = "created_at"
    readonly_fields = ("tenant", "created_at", "updated_at", "last_run_at", "run_count", "deleted_at", "deleted_by")


@admin.register(ReportRun)
class ReportRunAdmin(_TenantScopedAdmin):
    list_display = ("tenant", "report_key", "actor", "warehouse", "succeeded", "duration_ms", "row_count", "created_at")
    list_filter = ("tenant", "report_key", "succeeded")
    search_fields = ("report_key",)
    date_hierarchy = "created_at"
    ordering = ("-created_at", "-id")
    readonly_fields = ("tenant", "report_key", "actor", "warehouse", "scope_payload", "parameters", "duration_ms", "row_count", "succeeded", "error_message", "metadata", "created_at", "updated_at", "deleted_at", "deleted_by")