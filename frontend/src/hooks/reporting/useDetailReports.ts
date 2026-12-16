// frontend/src/hooks/reporting/useDetailReports.ts

import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearDetailErrors,
    fetchMovements,
    fetchMovementsSummary,
    fetchSalesPipeline,
    fetchSalesSummary,
    fetchSupplierPerformance,
    fetchSupplierSummary,
    resetDetail,
    selectMovements,
    selectMovementsCount,
    selectMovementsError,
    selectMovementsIsEmpty,
    selectMovementsLoading,
    selectMovementsSummary,
    selectMovementsSummaryError,
    selectMovementsSummaryLoading,
    selectSalesPipeline,
    selectSalesPipelineError,
    selectSalesPipelineLoading,
    selectSalesSummary,
    selectSalesSummaryError,
    selectSalesSummaryLoading,
    selectSupplierPerformance,
    selectSupplierPerformanceError,
    selectSupplierPerformanceLoading,
    selectSupplierSummary,
    selectSupplierSummaryError,
    selectSupplierSummaryLoading,
} from "@/store/reporting";
import type {
    MovementHistoryParams,
    MovementSummaryParams,
    SalesSummaryParams,
    SupplierPerformanceParams,
} from "@/types/reporting";

export interface UseDetailReportsResult {
    movements: ReturnType<typeof selectMovements>;
    movementsLoading: boolean;
    movementsError: string | null;
    movementsCount: number;
    movementsEmpty: boolean;
    movementsSummary: ReturnType<typeof selectMovementsSummary>;
    movementsSummaryLoading: boolean;
    movementsSummaryError: string | null;
    salesSummary: ReturnType<typeof selectSalesSummary>;
    salesSummaryLoading: boolean;
    salesSummaryError: string | null;
    salesPipeline: ReturnType<typeof selectSalesPipeline>;
    salesPipelineLoading: boolean;
    salesPipelineError: string | null;
    supplierSummary: ReturnType<typeof selectSupplierSummary>;
    supplierSummaryLoading: boolean;
    supplierSummaryError: string | null;
    supplierPerformance: ReturnType<typeof selectSupplierPerformance>;
    supplierPerformanceLoading: boolean;
    supplierPerformanceError: string | null;
    loadMovements: (slug: string, params?: MovementHistoryParams) => Promise<unknown>;
    loadMovementsSummary: (slug: string, params?: MovementSummaryParams) => Promise<unknown>;
    loadSalesSummary: (slug: string, params?: SalesSummaryParams) => Promise<unknown>;
    loadSalesPipeline: (slug: string, params?: SalesSummaryParams) => Promise<unknown>;
    loadSupplierSummary: (slug: string, params?: { days?: number }) => Promise<unknown>;
    loadSupplierPerformance: (slug: string, params?: SupplierPerformanceParams) => Promise<unknown>;
    clearErrors: () => void;
    reset: () => void;
}

export const useDetailReports = (): UseDetailReportsResult => {
    const dispatch = useAppDispatch();

    const movements = useAppSelector(selectMovements);
    const movementsLoading = useAppSelector(selectMovementsLoading);
    const movementsError = useAppSelector(selectMovementsError);
    const movementsCount = useAppSelector(selectMovementsCount);
    const movementsEmpty = useAppSelector(selectMovementsIsEmpty);

    const movementsSummary = useAppSelector(selectMovementsSummary);
    const movementsSummaryLoading = useAppSelector(selectMovementsSummaryLoading);
    const movementsSummaryError = useAppSelector(selectMovementsSummaryError);

    const salesSummary = useAppSelector(selectSalesSummary);
    const salesSummaryLoading = useAppSelector(selectSalesSummaryLoading);
    const salesSummaryError = useAppSelector(selectSalesSummaryError);

    const salesPipeline = useAppSelector(selectSalesPipeline);
    const salesPipelineLoading = useAppSelector(selectSalesPipelineLoading);
    const salesPipelineError = useAppSelector(selectSalesPipelineError);

    const supplierSummary = useAppSelector(selectSupplierSummary);
    const supplierSummaryLoading = useAppSelector(selectSupplierSummaryLoading);
    const supplierSummaryError = useAppSelector(selectSupplierSummaryError);

    const supplierPerformance = useAppSelector(selectSupplierPerformance);
    const supplierPerformanceLoading = useAppSelector(selectSupplierPerformanceLoading);
    const supplierPerformanceError = useAppSelector(selectSupplierPerformanceError);

    const loadMovements = useCallback((slug: string, params?: MovementHistoryParams) => dispatch(fetchMovements({ slug, params })), [dispatch]);
    const loadMovementsSummary = useCallback((slug: string, params?: MovementSummaryParams) => dispatch(fetchMovementsSummary({ slug, params })), [dispatch]);
    const loadSalesSummary = useCallback((slug: string, params?: SalesSummaryParams) => dispatch(fetchSalesSummary({ slug, params })), [dispatch]);
    const loadSalesPipeline = useCallback((slug: string, params?: SalesSummaryParams) => dispatch(fetchSalesPipeline({ slug, params })), [dispatch]);
    const loadSupplierSummary = useCallback((slug: string, params?: { days?: number }) => dispatch(fetchSupplierSummary({ slug, params })), [dispatch]);
    const loadSupplierPerformance = useCallback((slug: string, params?: SupplierPerformanceParams) => dispatch(fetchSupplierPerformance({ slug, params })), [dispatch]);

    const clearErrors = useCallback(() => dispatch(clearDetailErrors()), [dispatch]);
    const reset = useCallback(() => dispatch(resetDetail()), [dispatch]);

    return {
        movements, movementsLoading, movementsError, movementsCount, movementsEmpty,
        movementsSummary, movementsSummaryLoading, movementsSummaryError,
        salesSummary, salesSummaryLoading, salesSummaryError,
        salesPipeline, salesPipelineLoading, salesPipelineError,
        supplierSummary, supplierSummaryLoading, supplierSummaryError,
        supplierPerformance, supplierPerformanceLoading, supplierPerformanceError,
        loadMovements, loadMovementsSummary, loadSalesSummary, loadSalesPipeline,
        loadSupplierSummary, loadSupplierPerformance, clearErrors, reset,
    };
};