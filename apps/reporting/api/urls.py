# apps/reporting/api/urls.py
from django.urls import path

from apps.reporting.api.views.dashboard import DashboardCompositeView
from apps.reporting.api.views.execution import ReportRunView
from apps.reporting.api.views.export import (
    ExportJobCancelView,
    ExportJobCreateView,
    ExportJobDeleteView,
    ExportJobDetailView,
    ExportJobDownloadView,
    ExportJobListView,
    ExportJobStatusView,
)
from apps.reporting.api.views.inventory_overview import InventoryOverviewView
from apps.reporting.api.views.kpi import KpiView
from apps.reporting.api.views.low_stock import LowStockView
from apps.reporting.api.views.movement_history import MovementHistoryListView, MovementSummaryView
from apps.reporting.api.views.purchase_order_summary import PurchaseOrderSummaryView
from apps.reporting.api.views.recent_activity import RecentActivityPanelView
from apps.reporting.api.views.sales_summary import SalesPipelineView, SalesSummaryView
from apps.reporting.api.views.saved_report import (
    SavedReportDetailView,
    SavedReportListCreateView,
    SavedReportRunView,
    SavedReportSetDefaultView,
    SavedReportShareView,
    SavedReportUnshareView,
)
from apps.reporting.api.views.stock_by_category import StockByCategoryView
from apps.reporting.api.views.stock_by_location import StockByLocationView
from apps.reporting.api.views.stock_summary import StockSummaryView
from apps.reporting.api.views.supplier_summary import SupplierPerformanceView, SupplierSummaryView
from apps.reporting.api.views.top_moving import TopMovingView
from apps.reporting.api.views.warehouse_utilization import WarehouseUtilizationView

__all__ = ["urlpatterns", "reporting_urlpatterns", "dashboard_urlpatterns", "detail_urlpatterns", "export_urlpatterns", "saved_report_urlpatterns"]


dashboard_urlpatterns = [
    path("dashboard/", DashboardCompositeView.as_view(), name="dashboard-composite"),
    path("dashboard/kpi/", KpiView.as_view(), name="dashboard-kpi"),
    path("dashboard/inventory-overview/", InventoryOverviewView.as_view(), name="dashboard-inventory-overview"),
    path("dashboard/stock-by-location/", StockByLocationView.as_view(), name="dashboard-stock-by-location"),
    path("dashboard/stock-by-category/", StockByCategoryView.as_view(), name="dashboard-stock-by-category"),
    path("dashboard/low-stock/", LowStockView.as_view(), name="dashboard-low-stock"),
    path("dashboard/top-moving/", TopMovingView.as_view(), name="dashboard-top-moving"),
    path("dashboard/purchase-order-summary/", PurchaseOrderSummaryView.as_view(), name="dashboard-purchase-order-summary"),
    path("dashboard/stock-summary/", StockSummaryView.as_view(), name="dashboard-stock-summary"),
    path("dashboard/recent-activity/", RecentActivityPanelView.as_view(), name="dashboard-recent-activity"),
    path("dashboard/warehouse-utilization/", WarehouseUtilizationView.as_view(), name="dashboard-warehouse-utilization"),
]


detail_urlpatterns = [
    path("detail/movements/", MovementHistoryListView.as_view(), name="detail-movements"),
    path("detail/movements/summary/", MovementSummaryView.as_view(), name="detail-movements-summary"),
    path("detail/sales/summary/", SalesSummaryView.as_view(), name="detail-sales-summary"),
    path("detail/sales/pipeline/", SalesPipelineView.as_view(), name="detail-sales-pipeline"),
    path("detail/suppliers/summary/", SupplierSummaryView.as_view(), name="detail-suppliers-summary"),
    path("detail/suppliers/performance/", SupplierPerformanceView.as_view(), name="detail-suppliers-performance"),
]


export_urlpatterns = [
    path("exports/", ExportJobListView.as_view(), name="exports-list"),
    path("exports/create/", ExportJobCreateView.as_view(), name="exports-create"),
    path("exports/<int:job_id>/", ExportJobDetailView.as_view(), name="exports-detail"),
    path("exports/<int:job_id>/status/", ExportJobStatusView.as_view(), name="exports-status"),
    path("exports/<int:job_id>/download/", ExportJobDownloadView.as_view(), name="exports-download"),
    path("exports/<int:job_id>/cancel/", ExportJobCancelView.as_view(), name="exports-cancel"),
    path("exports/<int:job_id>/delete/", ExportJobDeleteView.as_view(), name="exports-delete"),
]


saved_report_urlpatterns = [
    path("saved-reports/", SavedReportListCreateView.as_view(), name="saved-reports-list-create"),
    path("saved-reports/<int:saved_report_id>/", SavedReportDetailView.as_view(), name="saved-reports-detail"),
    path("saved-reports/<int:saved_report_id>/run/", SavedReportRunView.as_view(), name="saved-reports-run"),
    path("saved-reports/<int:saved_report_id>/set-default/", SavedReportSetDefaultView.as_view(), name="saved-reports-set-default"),
    path("saved-reports/<int:saved_report_id>/share/", SavedReportShareView.as_view(), name="saved-reports-share"),
    path("saved-reports/<int:saved_report_id>/unshare/", SavedReportUnshareView.as_view(), name="saved-reports-unshare"),
]


execution_urlpatterns = [
    path("run/", ReportRunView.as_view(), name="run"),
]


reporting_urlpatterns = [
    *execution_urlpatterns,
    *dashboard_urlpatterns,
    *detail_urlpatterns,
    *export_urlpatterns,
    *saved_report_urlpatterns,
]


urlpatterns = reporting_urlpatterns