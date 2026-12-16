// frontend/src/store/reporting/slices/dashboard.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { PayloadAction } from "@reduxjs/toolkit";
import { dashboardService } from "@/services/reporting";
import type {
    DashboardCompositeData,
    DashboardCompositeParams,
    InventoryOverviewData,
    KpiData,
    LowStockData,
    PurchaseOrderSummaryData,
    RecentActivityData,
    StockByCategoryData,
    StockByLocationData,
    StockSummaryData,
    TopMovingData,
    WarehouseUtilizationData,
} from "@/types/reporting";

interface PanelState<T> {
    data: T | null;
    loading: boolean;
    error: string | null;
    lastFetchedAt: number | null;
}

export interface DashboardState {
    kpi: PanelState<KpiData>;
    inventoryOverview: PanelState<InventoryOverviewData>;
    stockByLocation: PanelState<StockByLocationData>;
    stockByCategory: PanelState<StockByCategoryData>;
    lowStock: PanelState<LowStockData>;
    topMoving: PanelState<TopMovingData>;
    purchaseOrderSummary: PanelState<PurchaseOrderSummaryData>;
    stockSummary: PanelState<StockSummaryData>;
    recentActivity: PanelState<RecentActivityData>;
    warehouseUtilization: PanelState<WarehouseUtilizationData>;
    composite: PanelState<DashboardCompositeData>;
    activePanel: string | null;
}

export interface DashboardThunkArgs {
    slug: string;
    params?: DashboardCompositeParams;
}

const initialPanel = <T>(): PanelState<T> => ({ data: null, loading: false, error: null, lastFetchedAt: null });

const initialState: DashboardState = {
    kpi: initialPanel<KpiData>(),
    inventoryOverview: initialPanel<InventoryOverviewData>(),
    stockByLocation: initialPanel<StockByLocationData>(),
    stockByCategory: initialPanel<StockByCategoryData>(),
    lowStock: initialPanel<LowStockData>(),
    topMoving: initialPanel<TopMovingData>(),
    purchaseOrderSummary: initialPanel<PurchaseOrderSummaryData>(),
    stockSummary: initialPanel<StockSummaryData>(),
    recentActivity: initialPanel<RecentActivityData>(),
    warehouseUtilization: initialPanel<WarehouseUtilizationData>(),
    composite: initialPanel<DashboardCompositeData>(),
    activePanel: null,
};

const toErrorMessage = (error: unknown): string => {
    if (error && typeof error === "object" && "message" in error) return String((error as { message?: string }).message ?? "Request failed.");
    return "Request failed.";
};

export const fetchDashboardComposite = createAsyncThunk(
    "reporting/dashboard/fetchComposite",
    async ({ slug, params }: DashboardThunkArgs, { rejectWithValue }) => {
        try { return await dashboardService.getComposite(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchKpi = createAsyncThunk(
    "reporting/dashboard/fetchKpi",
    async ({ slug, params }: { slug: string; params?: { days?: number } }, { rejectWithValue }) => {
        try { return await dashboardService.getKpi(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchInventoryOverview = createAsyncThunk(
    "reporting/dashboard/fetchInventoryOverview",
    async ({ slug, params }: { slug: string; params?: { days?: number } }, { rejectWithValue }) => {
        try { return await dashboardService.getInventoryOverview(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchStockByLocation = createAsyncThunk(
    "reporting/dashboard/fetchStockByLocation",
    async ({ slug }: { slug: string }, { rejectWithValue }) => {
        try { return await dashboardService.getStockByLocation(slug); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchStockByCategory = createAsyncThunk(
    "reporting/dashboard/fetchStockByCategory",
    async ({ slug }: { slug: string }, { rejectWithValue }) => {
        try { return await dashboardService.getStockByCategory(slug); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchLowStock = createAsyncThunk(
    "reporting/dashboard/fetchLowStock",
    async ({ slug, params }: { slug: string; params?: { threshold?: number; limit?: number } }, { rejectWithValue }) => {
        try { return await dashboardService.getLowStock(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchTopMoving = createAsyncThunk(
    "reporting/dashboard/fetchTopMoving",
    async ({ slug, params }: { slug: string; params?: { days?: number; limit?: number } }, { rejectWithValue }) => {
        try { return await dashboardService.getTopMoving(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchPurchaseOrderSummary = createAsyncThunk(
    "reporting/dashboard/fetchPurchaseOrderSummary",
    async ({ slug, params }: { slug: string; params?: { days?: number } }, { rejectWithValue }) => {
        try { return await dashboardService.getPurchaseOrderSummary(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchStockSummary = createAsyncThunk(
    "reporting/dashboard/fetchStockSummary",
    async ({ slug, params }: { slug: string; params?: { days?: number } }, { rejectWithValue }) => {
        try { return await dashboardService.getStockSummary(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchRecentActivity = createAsyncThunk(
    "reporting/dashboard/fetchRecentActivity",
    async ({ slug, params }: { slug: string; params?: { limit?: number } }, { rejectWithValue }) => {
        try { return await dashboardService.getRecentActivity(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchWarehouseUtilization = createAsyncThunk(
    "reporting/dashboard/fetchWarehouseUtilization",
    async ({ slug }: { slug: string }, { rejectWithValue }) => {
        try { return await dashboardService.getWarehouseUtilization(slug); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

const dashboardSlice = createSlice({
    name: "reporting/dashboard",
    initialState,
    reducers: {
        clearDashboardError(state) {
            state.composite.error = null;
            state.kpi.error = null;
            state.inventoryOverview.error = null;
            state.stockByLocation.error = null;
            state.stockByCategory.error = null;
            state.lowStock.error = null;
            state.topMoving.error = null;
            state.purchaseOrderSummary.error = null;
            state.stockSummary.error = null;
            state.recentActivity.error = null;
            state.warehouseUtilization.error = null;
        },
        setActivePanel(state, action: PayloadAction<string | null>) {
            state.activePanel = action.payload;
        },
        resetDashboard() {
            return initialState;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchDashboardComposite.pending, (state) => {
                state.composite.loading = true;
                state.composite.error = null;
            })
            .addCase(fetchDashboardComposite.fulfilled, (state, action) => {
                const fetchedAt = Date.now();
                state.composite.loading = false;
                state.composite.data = action.payload;
                state.composite.lastFetchedAt = fetchedAt;
                state.kpi.data = action.payload.kpi;
                state.kpi.lastFetchedAt = fetchedAt;
                state.inventoryOverview.data = action.payload.inventory_overview;
                state.inventoryOverview.lastFetchedAt = fetchedAt;
                state.stockByLocation.data = action.payload.stock_by_location;
                state.stockByLocation.lastFetchedAt = fetchedAt;
                state.stockByCategory.data = action.payload.stock_by_category;
                state.stockByCategory.lastFetchedAt = fetchedAt;
                state.lowStock.data = action.payload.low_stock;
                state.lowStock.lastFetchedAt = fetchedAt;
                state.topMoving.data = action.payload.top_moving;
                state.topMoving.lastFetchedAt = fetchedAt;
                state.purchaseOrderSummary.data = action.payload.purchase_order_summary;
                state.purchaseOrderSummary.lastFetchedAt = fetchedAt;
                state.stockSummary.data = action.payload.stock_summary;
                state.stockSummary.lastFetchedAt = fetchedAt;
                state.recentActivity.data = action.payload.recent_activity;
                state.recentActivity.lastFetchedAt = fetchedAt;
                state.warehouseUtilization.data = action.payload.warehouse_utilization;
                state.warehouseUtilization.lastFetchedAt = fetchedAt;
            })
            .addCase(fetchDashboardComposite.rejected, (state, action) => {
                state.composite.loading = false;
                state.composite.error = (action.payload as string) ?? "Failed to load dashboard.";
            })
            .addCase(fetchKpi.pending, (state) => { state.kpi.loading = true; state.kpi.error = null; })
            .addCase(fetchKpi.fulfilled, (state, action) => { state.kpi.loading = false; state.kpi.data = action.payload; state.kpi.lastFetchedAt = Date.now(); })
            .addCase(fetchKpi.rejected, (state, action) => { state.kpi.loading = false; state.kpi.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchInventoryOverview.pending, (state) => { state.inventoryOverview.loading = true; state.inventoryOverview.error = null; })
            .addCase(fetchInventoryOverview.fulfilled, (state, action) => { state.inventoryOverview.loading = false; state.inventoryOverview.data = action.payload; state.inventoryOverview.lastFetchedAt = Date.now(); })
            .addCase(fetchInventoryOverview.rejected, (state, action) => { state.inventoryOverview.loading = false; state.inventoryOverview.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchStockByLocation.pending, (state) => { state.stockByLocation.loading = true; state.stockByLocation.error = null; })
            .addCase(fetchStockByLocation.fulfilled, (state, action) => { state.stockByLocation.loading = false; state.stockByLocation.data = action.payload; state.stockByLocation.lastFetchedAt = Date.now(); })
            .addCase(fetchStockByLocation.rejected, (state, action) => { state.stockByLocation.loading = false; state.stockByLocation.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchStockByCategory.pending, (state) => { state.stockByCategory.loading = true; state.stockByCategory.error = null; })
            .addCase(fetchStockByCategory.fulfilled, (state, action) => { state.stockByCategory.loading = false; state.stockByCategory.data = action.payload; state.stockByCategory.lastFetchedAt = Date.now(); })
            .addCase(fetchStockByCategory.rejected, (state, action) => { state.stockByCategory.loading = false; state.stockByCategory.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchLowStock.pending, (state) => { state.lowStock.loading = true; state.lowStock.error = null; })
            .addCase(fetchLowStock.fulfilled, (state, action) => { state.lowStock.loading = false; state.lowStock.data = action.payload; state.lowStock.lastFetchedAt = Date.now(); })
            .addCase(fetchLowStock.rejected, (state, action) => { state.lowStock.loading = false; state.lowStock.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchTopMoving.pending, (state) => { state.topMoving.loading = true; state.topMoving.error = null; })
            .addCase(fetchTopMoving.fulfilled, (state, action) => { state.topMoving.loading = false; state.topMoving.data = action.payload; state.topMoving.lastFetchedAt = Date.now(); })
            .addCase(fetchTopMoving.rejected, (state, action) => { state.topMoving.loading = false; state.topMoving.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchPurchaseOrderSummary.pending, (state) => { state.purchaseOrderSummary.loading = true; state.purchaseOrderSummary.error = null; })
            .addCase(fetchPurchaseOrderSummary.fulfilled, (state, action) => { state.purchaseOrderSummary.loading = false; state.purchaseOrderSummary.data = action.payload; state.purchaseOrderSummary.lastFetchedAt = Date.now(); })
            .addCase(fetchPurchaseOrderSummary.rejected, (state, action) => { state.purchaseOrderSummary.loading = false; state.purchaseOrderSummary.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchStockSummary.pending, (state) => { state.stockSummary.loading = true; state.stockSummary.error = null; })
            .addCase(fetchStockSummary.fulfilled, (state, action) => { state.stockSummary.loading = false; state.stockSummary.data = action.payload; state.stockSummary.lastFetchedAt = Date.now(); })
            .addCase(fetchStockSummary.rejected, (state, action) => { state.stockSummary.loading = false; state.stockSummary.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchRecentActivity.pending, (state) => { state.recentActivity.loading = true; state.recentActivity.error = null; })
            .addCase(fetchRecentActivity.fulfilled, (state, action) => { state.recentActivity.loading = false; state.recentActivity.data = action.payload; state.recentActivity.lastFetchedAt = Date.now(); })
            .addCase(fetchRecentActivity.rejected, (state, action) => { state.recentActivity.loading = false; state.recentActivity.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchWarehouseUtilization.pending, (state) => { state.warehouseUtilization.loading = true; state.warehouseUtilization.error = null; })
            .addCase(fetchWarehouseUtilization.fulfilled, (state, action) => { state.warehouseUtilization.loading = false; state.warehouseUtilization.data = action.payload; state.warehouseUtilization.lastFetchedAt = Date.now(); })
            .addCase(fetchWarehouseUtilization.rejected, (state, action) => { state.warehouseUtilization.loading = false; state.warehouseUtilization.error = (action.payload as string) ?? "Failed."; });
    },
});

export const { clearDashboardError, setActivePanel, resetDashboard } = dashboardSlice.actions;
export const dashboardReducer = dashboardSlice.reducer;
export const dashboardActions = dashboardSlice.actions;
export default dashboardSlice.reducer;