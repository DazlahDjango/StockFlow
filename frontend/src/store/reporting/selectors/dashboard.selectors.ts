// frontend/src/store/reporting/selectors/dashboard.selectors.ts

import type { RootState } from "@/store/types";

export const selectKpiPanel = (state: RootState) => state.reporting.dashboard.kpi;

export const selectKpi = (state: RootState) => state.reporting.dashboard.kpi.data;

export const selectKpiLoading = (state: RootState) => state.reporting.dashboard.kpi.loading;

export const selectKpiError = (state: RootState) => state.reporting.dashboard.kpi.error;

export const selectKpiLastFetchedAt = (state: RootState) => state.reporting.dashboard.kpi.lastFetchedAt;

export const selectInventoryOverviewPanel = (state: RootState) => state.reporting.dashboard.inventoryOverview;

export const selectInventoryOverview = (state: RootState) => state.reporting.dashboard.inventoryOverview.data;

export const selectInventoryOverviewLoading = (state: RootState) => state.reporting.dashboard.inventoryOverview.loading;

export const selectInventoryOverviewError = (state: RootState) => state.reporting.dashboard.inventoryOverview.error;

export const selectStockByLocationPanel = (state: RootState) => state.reporting.dashboard.stockByLocation;

export const selectStockByLocation = (state: RootState) => state.reporting.dashboard.stockByLocation.data;

export const selectStockByLocationLoading = (state: RootState) => state.reporting.dashboard.stockByLocation.loading;

export const selectStockByLocationError = (state: RootState) => state.reporting.dashboard.stockByLocation.error;

export const selectStockByCategoryPanel = (state: RootState) => state.reporting.dashboard.stockByCategory;

export const selectStockByCategory = (state: RootState) => state.reporting.dashboard.stockByCategory.data;

export const selectStockByCategoryLoading = (state: RootState) => state.reporting.dashboard.stockByCategory.loading;

export const selectStockByCategoryError = (state: RootState) => state.reporting.dashboard.stockByCategory.error;

export const selectLowStockPanel = (state: RootState) => state.reporting.dashboard.lowStock;

export const selectLowStock = (state: RootState) => state.reporting.dashboard.lowStock.data;

export const selectLowStockLoading = (state: RootState) => state.reporting.dashboard.lowStock.loading;

export const selectLowStockError = (state: RootState) => state.reporting.dashboard.lowStock.error;

export const selectTopMovingPanel = (state: RootState) => state.reporting.dashboard.topMoving;

export const selectTopMoving = (state: RootState) => state.reporting.dashboard.topMoving.data;

export const selectTopMovingLoading = (state: RootState) => state.reporting.dashboard.topMoving.loading;

export const selectTopMovingError = (state: RootState) => state.reporting.dashboard.topMoving.error;

export const selectPurchaseOrderSummaryPanel = (state: RootState) => state.reporting.dashboard.purchaseOrderSummary;

export const selectPurchaseOrderSummary = (state: RootState) => state.reporting.dashboard.purchaseOrderSummary.data;

export const selectPurchaseOrderSummaryLoading = (state: RootState) => state.reporting.dashboard.purchaseOrderSummary.loading;

export const selectPurchaseOrderSummaryError = (state: RootState) => state.reporting.dashboard.purchaseOrderSummary.error;

export const selectStockSummaryPanel = (state: RootState) => state.reporting.dashboard.stockSummary;

export const selectStockSummary = (state: RootState) => state.reporting.dashboard.stockSummary.data;

export const selectStockSummaryLoading = (state: RootState) => state.reporting.dashboard.stockSummary.loading;

export const selectStockSummaryError = (state: RootState) => state.reporting.dashboard.stockSummary.error;

export const selectRecentActivityPanel = (state: RootState) => state.reporting.dashboard.recentActivity;

export const selectRecentActivity = (state: RootState) => state.reporting.dashboard.recentActivity.data;

export const selectRecentActivityLoading = (state: RootState) => state.reporting.dashboard.recentActivity.loading;

export const selectRecentActivityError = (state: RootState) => state.reporting.dashboard.recentActivity.error;

export const selectWarehouseUtilizationPanel = (state: RootState) => state.reporting.dashboard.warehouseUtilization;

export const selectWarehouseUtilization = (state: RootState) => state.reporting.dashboard.warehouseUtilization.data;

export const selectWarehouseUtilizationLoading = (state: RootState) => state.reporting.dashboard.warehouseUtilization.loading;

export const selectWarehouseUtilizationError = (state: RootState) => state.reporting.dashboard.warehouseUtilization.error;

export const selectDashboardCompositePanel = (state: RootState) => state.reporting.dashboard.composite;

export const selectDashboardComposite = (state: RootState) => state.reporting.dashboard.composite.data;

export const selectDashboardCompositeLoading = (state: RootState) => state.reporting.dashboard.composite.loading;

export const selectDashboardCompositeError = (state: RootState) => state.reporting.dashboard.composite.error;

export const selectDashboardActivePanel = (state: RootState) => state.reporting.dashboard.activePanel;

export const selectAnyDashboardLoading = (state: RootState): boolean => {
    const d = state.reporting.dashboard;
    return Boolean(
        d.composite.loading ||
        d.kpi.loading ||
        d.inventoryOverview.loading ||
        d.stockByLocation.loading ||
        d.stockByCategory.loading ||
        d.lowStock.loading ||
        d.topMoving.loading ||
        d.purchaseOrderSummary.loading ||
        d.stockSummary.loading ||
        d.recentActivity.loading ||
        d.warehouseUtilization.loading
    );
};

export const selectDashboardHasError = (state: RootState): boolean => Boolean(state.reporting.dashboard.composite.error);