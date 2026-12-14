# apps/reporting/access/reporting_report_registry.py
from apps.reporting.access.report_registry import ReportDefinition, ReportRegistry

__all__ = ["REPORTING_REPORT_REGISTRY", "register_reporting_report_definitions"]

REPORTING_REPORT_REGISTRY = {
    "reporting.snapshots.stock.list": ReportDefinition(key="reporting.snapshots.stock.list", permission="reporting.snapshot.view", provider="apps.reporting.services.data.reporting:get_daily_stock_snapshots", warehouse_scope=True, label="Daily stock snapshots", category="reporting"),
    "reporting.snapshots.movement.list": ReportDefinition(key="reporting.snapshots.movement.list", permission="reporting.snapshot.view", provider="apps.reporting.services.data.reporting:get_daily_movement_aggregates", warehouse_scope=True, label="Daily movement aggregates", category="reporting"),
    "reporting.snapshots.sales.list": ReportDefinition(key="reporting.snapshots.sales.list", permission="reporting.snapshot.view", provider="apps.reporting.services.data.reporting:get_daily_sales_aggregates", warehouse_scope=True, label="Daily sales aggregates", category="reporting"),
    "reporting.snapshots.procurement.list": ReportDefinition(key="reporting.snapshots.procurement.list", permission="reporting.snapshot.view", provider="apps.reporting.services.data.reporting:get_daily_procurement_aggregates", warehouse_scope=True, label="Daily procurement aggregates", category="reporting"),
    "reporting.snapshots.supplier.list": ReportDefinition(key="reporting.snapshots.supplier.list", permission="reporting.snapshot.view", provider="apps.reporting.services.data.reporting:get_daily_supplier_aggregates", warehouse_scope=False, label="Daily supplier aggregates", category="reporting"),
    "reporting.snapshots.warehouse.list": ReportDefinition(key="reporting.snapshots.warehouse.list", permission="reporting.snapshot.view", provider="apps.reporting.services.data.reporting:get_daily_warehouse_aggregates", warehouse_scope=True, label="Daily warehouse aggregates", category="reporting"),
    "reporting.aggregates.stock.list": ReportDefinition(key="reporting.aggregates.stock.list", permission="reporting.aggregate.view", provider="apps.reporting.services.data.reporting:get_stock_aggregates", warehouse_scope=True, label="Stock aggregates", category="reporting"),
    "reporting.aggregates.movement.list": ReportDefinition(key="reporting.aggregates.movement.list", permission="reporting.aggregate.view", provider="apps.reporting.services.data.reporting:get_movement_aggregates", warehouse_scope=True, label="Movement aggregates", category="reporting"),
    "reporting.aggregates.sales.list": ReportDefinition(key="reporting.aggregates.sales.list", permission="reporting.aggregate.view", provider="apps.reporting.services.data.reporting:get_sales_aggregates", warehouse_scope=True, label="Sales aggregates", category="reporting"),
    "reporting.aggregates.procurement.list": ReportDefinition(key="reporting.aggregates.procurement.list", permission="reporting.aggregate.view", provider="apps.reporting.services.data.reporting:get_procurement_aggregates", warehouse_scope=True, label="Procurement aggregates", category="reporting"),
    "reporting.aggregates.supplier.list": ReportDefinition(key="reporting.aggregates.supplier.list", permission="reporting.aggregate.view", provider="apps.reporting.services.data.reporting:get_supplier_aggregates", warehouse_scope=False, label="Supplier aggregates", category="reporting"),
    "reporting.aggregates.warehouse.list": ReportDefinition(key="reporting.aggregates.warehouse.list", permission="reporting.aggregate.view", provider="apps.reporting.services.data.reporting:get_warehouse_aggregates", warehouse_scope=True, label="Warehouse aggregates", category="reporting"),
    "reporting.activity.feed.list": ReportDefinition(key="reporting.activity.feed.list", permission="reporting.activity.view", provider="apps.reporting.services.data.reporting:get_activity_feed_entries", warehouse_scope=False, label="Activity feed entries", category="reporting"),
    "reporting.activity.audit.list": ReportDefinition(key="reporting.activity.audit.list", permission="reporting.activity.view", provider="apps.reporting.services.data.reporting:get_audit_activity_entries", warehouse_scope=False, label="Audit activity entries", category="reporting"),
    "reporting.export_jobs.list": ReportDefinition(key="reporting.export_jobs.list", permission="reporting.export.view", provider="apps.reporting.services.data.reporting:get_export_jobs", warehouse_scope=False, label="Export jobs", category="reporting"),
    "reporting.saved_reports.list": ReportDefinition(key="reporting.saved_reports.list", permission="reporting.saved_report.view", provider="apps.reporting.services.data.reporting:get_saved_report_definitions", warehouse_scope=False, label="Saved report definitions", category="reporting"),
    "reporting.report_runs.list": ReportDefinition(key="reporting.report_runs.list", permission="reporting.dashboard.view", provider="apps.reporting.services.data.reporting:get_report_runs", warehouse_scope=False, label="Report runs", category="reporting"),
}


def register_reporting_report_definitions() -> None:
    for definition in REPORTING_REPORT_REGISTRY.values():
        ReportRegistry.register(definition)