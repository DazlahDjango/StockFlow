// frontend/src/hooks/reporting/index.ts — add the useDetailReports export line

export { useDashboard, useDashboardPanels, type UseDashboardOptions, type UseDashboardResult } from "./useDashboard";
export { useDetailReports, type UseDetailReportsResult } from "./useDetailReports";
export { useDashboardDateRange, type UseDashboardDateRangeResult } from "./useDashboardDateRange";
export { useWarehouseScope, type UseWarehouseScopeResult } from "./useWarehouseScope";
export { useReportDefinitions, type UseReportDefinitionsResult, type ReportCatalogEntry } from "./useReportDefinitions";
export { useReportExecution, type UseReportExecutionOptions, type UseReportExecutionResult } from "./useReportExecution";
export { useExports, type UseExportsOptions, type UseExportsResult } from "./useExports";
export { useSavedReports, type UseSavedReportsOptions, type UseSavedReportsResult } from "./useSavedReports";
export { useReportExport, type UseReportExportOptions, type UseReportExportResult } from "./useReportExport";
export { useRecentActivity, type UseRecentActivityOptions, type RecentActivityItem } from "./useRecentActivity";
export { useMovementFilters, useSupplierPerformanceFilters, type MovementFilters, type UseMovementFiltersResult, type UseSupplierPerformanceFiltersResult } from "./useReportingFilters";
export { useReportPolling, type UseReportPollingOptions } from "./useReportPolling";