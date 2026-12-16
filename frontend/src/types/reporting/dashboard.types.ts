// frontend/src/types/reporting/dashboard.types.ts

import type { InventoryOverviewData } from "./inventoryOverview.types";
import type { KpiData } from "./kpi.types";
import type { LowStockData } from "./lowStock.types";
import type { PurchaseOrderSummaryData } from "./purchaseOrderSummary.types";
import type { RecentActivityData } from "./recentActivity.types";
import type { StockByCategoryData } from "./stockByCategory.types";
import type { StockByLocationData } from "./stockByLocation.types";
import type { StockSummaryData } from "./stockSummary.types";
import type { TopMovingData } from "./topMoving.types";
import type { WarehouseUtilizationData } from "./warehouseUtilization.types";

export interface DashboardCompositeData {
    kpi: KpiData;
    inventory_overview: InventoryOverviewData;
    stock_by_location: StockByLocationData;
    stock_by_category: StockByCategoryData;
    low_stock: LowStockData;
    top_moving: TopMovingData;
    purchase_order_summary: PurchaseOrderSummaryData;
    stock_summary: StockSummaryData;
    recent_activity: RecentActivityData;
    warehouse_utilization: WarehouseUtilizationData;
}

export interface DashboardCompositeParams {
    days?: number;
    low_stock_threshold?: number;
    top_moving_limit?: number;
    activity_limit?: number;
}