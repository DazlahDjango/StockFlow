// frontend/src/hooks/reporting/useDashboard.ts — patch (add UseDashboardResult interface + export)

import { useCallback, useEffect, useRef } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearDashboardError,
    fetchDashboardComposite,
    fetchInventoryOverview,
    fetchKpi,
    fetchLowStock,
    fetchPurchaseOrderSummary,
    fetchRecentActivity,
    fetchStockByCategory,
    fetchStockByLocation,
    fetchStockSummary,
    fetchTopMoving,
    fetchWarehouseUtilization,
    resetDashboard,
    setActivePanel,
    selectAnyDashboardLoading,
    selectDashboardComposite,
    selectDashboardCompositeError,
    selectDashboardCompositeLoading,
    selectDashboardHasError,
    selectInventoryOverview,
    selectInventoryOverviewError,
    selectInventoryOverviewLoading,
    selectKpi,
    selectKpiError,
    selectKpiLoading,
    selectLowStock,
    selectLowStockError,
    selectLowStockLoading,
    selectPurchaseOrderSummary,
    selectPurchaseOrderSummaryError,
    selectPurchaseOrderSummaryLoading,
    selectRecentActivity,
    selectRecentActivityError,
    selectRecentActivityLoading,
    selectStockByCategory,
    selectStockByCategoryError,
    selectStockByCategoryLoading,
    selectStockByLocation,
    selectStockByLocationError,
    selectStockByLocationLoading,
    selectStockSummary,
    selectStockSummaryError,
    selectStockSummaryLoading,
    selectTopMoving,
    selectTopMovingError,
    selectTopMovingLoading,
    selectWarehouseUtilization,
    selectWarehouseUtilizationError,
    selectWarehouseUtilizationLoading,
} from "@/store/reporting";
import type { DashboardCompositeData, DashboardCompositeParams } from "@/types/reporting";

export interface UseDashboardOptions {
    slug: string;
    params?: DashboardCompositeParams;
    autoLoad?: boolean;
    refetchOnSlugChange?: boolean;
}

export interface UseDashboardResult {
    composite: DashboardCompositeData | null;
    compositeLoading: boolean;
    compositeError: string | null;
    anyLoading: boolean;
    hasError: boolean;
    load: (override?: DashboardCompositeParams) => Promise<unknown>;
    refresh: () => Promise<unknown>;
    loadKpi: (p?: { days?: number }) => Promise<unknown>;
    loadInventoryOverview: (p?: { days?: number }) => Promise<unknown>;
    loadStockByLocation: () => Promise<unknown>;
    loadStockByCategory: () => Promise<unknown>;
    loadLowStock: (p?: { threshold?: number; limit?: number }) => Promise<unknown>;
    loadTopMoving: (p?: { days?: number; limit?: number }) => Promise<unknown>;
    loadPurchaseOrderSummary: (p?: { days?: number }) => Promise<unknown>;
    loadStockSummary: (p?: { days?: number }) => Promise<unknown>;
    loadRecentActivity: (p?: { limit?: number }) => Promise<unknown>;
    loadWarehouseUtilization: () => Promise<unknown>;
    setActive: (panel: string | null) => unknown;
    clearError: () => unknown;
    reset: () => unknown;
}

export const useDashboard = (options: UseDashboardOptions): UseDashboardResult => {
    const { slug, params, autoLoad = true, refetchOnSlugChange = true } = options;
    const dispatch = useAppDispatch();
    const lastLoadedSlugRef = useRef<string | null>(null);

    const composite = useAppSelector(selectDashboardComposite);
    const compositeLoading = useAppSelector(selectDashboardCompositeLoading);
    const compositeError = useAppSelector(selectDashboardCompositeError);
    const anyLoading = useAppSelector(selectAnyDashboardLoading);
    const hasError = useAppSelector(selectDashboardHasError);

    const load = useCallback(
        (override?: DashboardCompositeParams) => {
            if (!slug) return Promise.resolve();
            return dispatch(fetchDashboardComposite({ slug, params: override ?? params }));
        },
        [dispatch, slug, params]
    );

    const refresh = useCallback(() => load(params), [load, params]);

    const loadKpi = useCallback((p?: { days?: number }) => dispatch(fetchKpi({ slug, params: p })), [dispatch, slug]);
    const loadInventoryOverview = useCallback((p?: { days?: number }) => dispatch(fetchInventoryOverview({ slug, params: p })), [dispatch, slug]);
    const loadStockByLocation = useCallback(() => dispatch(fetchStockByLocation({ slug })), [dispatch, slug]);
    const loadStockByCategory = useCallback(() => dispatch(fetchStockByCategory({ slug })), [dispatch, slug]);
    const loadLowStock = useCallback((p?: { threshold?: number; limit?: number }) => dispatch(fetchLowStock({ slug, params: p })), [dispatch, slug]);
    const loadTopMoving = useCallback((p?: { days?: number; limit?: number }) => dispatch(fetchTopMoving({ slug, params: p })), [dispatch, slug]);
    const loadPurchaseOrderSummary = useCallback((p?: { days?: number }) => dispatch(fetchPurchaseOrderSummary({ slug, params: p })), [dispatch, slug]);
    const loadStockSummary = useCallback((p?: { days?: number }) => dispatch(fetchStockSummary({ slug, params: p })), [dispatch, slug]);
    const loadRecentActivity = useCallback((p?: { limit?: number }) => dispatch(fetchRecentActivity({ slug, params: p })), [dispatch, slug]);
    const loadWarehouseUtilization = useCallback(() => dispatch(fetchWarehouseUtilization({ slug })), [dispatch, slug]);

    const setActive = useCallback((panel: string | null) => dispatch(setActivePanel(panel)), [dispatch]);
    const clearError = useCallback(() => dispatch(clearDashboardError()), [dispatch]);
    const reset = useCallback(() => dispatch(resetDashboard()), [dispatch]);

    useEffect(() => {
        if (!autoLoad || !slug) return;
        if (!refetchOnSlugChange && lastLoadedSlugRef.current === slug) return;
        lastLoadedSlugRef.current = slug;
        load();
    }, [autoLoad, refetchOnSlugChange, slug, load]);

    return {
        composite,
        compositeLoading,
        compositeError,
        anyLoading,
        hasError,
        load,
        refresh,
        loadKpi,
        loadInventoryOverview,
        loadStockByLocation,
        loadStockByCategory,
        loadLowStock,
        loadTopMoving,
        loadPurchaseOrderSummary,
        loadStockSummary,
        loadRecentActivity,
        loadWarehouseUtilization,
        setActive,
        clearError,
        reset,
    };
};

export const useDashboardPanels = () => {
    const dispatch = useAppDispatch();
    const kpi = useAppSelector(selectKpi);
    const kpiLoading = useAppSelector(selectKpiLoading);
    const kpiError = useAppSelector(selectKpiError);
    const inventoryOverview = useAppSelector(selectInventoryOverview);
    const inventoryOverviewLoading = useAppSelector(selectInventoryOverviewLoading);
    const inventoryOverviewError = useAppSelector(selectInventoryOverviewError);
    const stockByLocation = useAppSelector(selectStockByLocation);
    const stockByLocationLoading = useAppSelector(selectStockByLocationLoading);
    const stockByLocationError = useAppSelector(selectStockByLocationError);
    const stockByCategory = useAppSelector(selectStockByCategory);
    const stockByCategoryLoading = useAppSelector(selectStockByCategoryLoading);
    const stockByCategoryError = useAppSelector(selectStockByCategoryError);
    const lowStock = useAppSelector(selectLowStock);
    const lowStockLoading = useAppSelector(selectLowStockLoading);
    const lowStockError = useAppSelector(selectLowStockError);
    const topMoving = useAppSelector(selectTopMoving);
    const topMovingLoading = useAppSelector(selectTopMovingLoading);
    const topMovingError = useAppSelector(selectTopMovingError);
    const purchaseOrderSummary = useAppSelector(selectPurchaseOrderSummary);
    const purchaseOrderSummaryLoading = useAppSelector(selectPurchaseOrderSummaryLoading);
    const purchaseOrderSummaryError = useAppSelector(selectPurchaseOrderSummaryError);
    const stockSummary = useAppSelector(selectStockSummary);
    const stockSummaryLoading = useAppSelector(selectStockSummaryLoading);
    const stockSummaryError = useAppSelector(selectStockSummaryError);
    const recentActivity = useAppSelector(selectRecentActivity);
    const recentActivityLoading = useAppSelector(selectRecentActivityLoading);
    const recentActivityError = useAppSelector(selectRecentActivityError);
    const warehouseUtilization = useAppSelector(selectWarehouseUtilization);
    const warehouseUtilizationLoading = useAppSelector(selectWarehouseUtilizationLoading);
    const warehouseUtilizationError = useAppSelector(selectWarehouseUtilizationError);

    const loadKpi = useCallback((slug: string, days?: number) => dispatch(fetchKpi({ slug, params: days !== undefined ? { days } : undefined })), [dispatch]);
    const loadInventoryOverview = useCallback((slug: string, days?: number) => dispatch(fetchInventoryOverview({ slug, params: days !== undefined ? { days } : undefined })), [dispatch]);
    const loadStockByLocation = useCallback((slug: string) => dispatch(fetchStockByLocation({ slug })), [dispatch]);
    const loadStockByCategory = useCallback((slug: string) => dispatch(fetchStockByCategory({ slug })), [dispatch]);
    const loadLowStock = useCallback((slug: string, params?: { threshold?: number; limit?: number }) => dispatch(fetchLowStock({ slug, params })), [dispatch]);
    const loadTopMoving = useCallback((slug: string, params?: { days?: number; limit?: number }) => dispatch(fetchTopMoving({ slug, params })), [dispatch]);
    const loadPurchaseOrderSummary = useCallback((slug: string, days?: number) => dispatch(fetchPurchaseOrderSummary({ slug, params: days !== undefined ? { days } : undefined })), [dispatch]);
    const loadStockSummary = useCallback((slug: string, days?: number) => dispatch(fetchStockSummary({ slug, params: days !== undefined ? { days } : undefined })), [dispatch]);
    const loadRecentActivity = useCallback((slug: string, limit?: number) => dispatch(fetchRecentActivity({ slug, params: limit !== undefined ? { limit } : undefined })), [dispatch]);
    const loadWarehouseUtilization = useCallback((slug: string) => dispatch(fetchWarehouseUtilization({ slug })), [dispatch]);

    return {
        kpi, kpiLoading, kpiError,
        inventoryOverview, inventoryOverviewLoading, inventoryOverviewError,
        stockByLocation, stockByLocationLoading, stockByLocationError,
        stockByCategory, stockByCategoryLoading, stockByCategoryError,
        lowStock, lowStockLoading, lowStockError,
        topMoving, topMovingLoading, topMovingError,
        purchaseOrderSummary, purchaseOrderSummaryLoading, purchaseOrderSummaryError,
        stockSummary, stockSummaryLoading, stockSummaryError,
        recentActivity, recentActivityLoading, recentActivityError,
        warehouseUtilization, warehouseUtilizationLoading, warehouseUtilizationError,
        loadKpi, loadInventoryOverview, loadStockByLocation, loadStockByCategory,
        loadLowStock, loadTopMoving, loadPurchaseOrderSummary, loadStockSummary,
        loadRecentActivity, loadWarehouseUtilization,
    };
};