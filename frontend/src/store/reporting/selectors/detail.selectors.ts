// frontend/src/store/reporting/selectors/detail.selectors.ts

import type { RootState } from "@/store/types";

export const selectMovementsSlice = (state: RootState) => state.reporting.detail.movements;

export const selectMovements = (state: RootState) => state.reporting.detail.movements.items;

export const selectMovementsLoading = (state: RootState) => state.reporting.detail.movements.loading;

export const selectMovementsError = (state: RootState) => state.reporting.detail.movements.error;

export const selectMovementsCount = (state: RootState) => state.reporting.detail.movements.items.length;

export const selectMovementsIsEmpty = (state: RootState): boolean => {
    const m = state.reporting.detail.movements;
    return m.items.length === 0 && !m.loading;
};

export const selectMovementsSummarySlice = (state: RootState) => state.reporting.detail.movementsSummary;

export const selectMovementsSummary = (state: RootState) => state.reporting.detail.movementsSummary.data;

export const selectMovementsSummaryLoading = (state: RootState) => state.reporting.detail.movementsSummary.loading;

export const selectMovementsSummaryError = (state: RootState) => state.reporting.detail.movementsSummary.error;

export const selectSalesSummarySlice = (state: RootState) => state.reporting.detail.salesSummary;

export const selectSalesSummary = (state: RootState) => state.reporting.detail.salesSummary.data;

export const selectSalesSummaryLoading = (state: RootState) => state.reporting.detail.salesSummary.loading;

export const selectSalesSummaryError = (state: RootState) => state.reporting.detail.salesSummary.error;

export const selectSalesPipelineSlice = (state: RootState) => state.reporting.detail.salesPipeline;

export const selectSalesPipeline = (state: RootState) => state.reporting.detail.salesPipeline.data;

export const selectSalesPipelineLoading = (state: RootState) => state.reporting.detail.salesPipeline.loading;

export const selectSalesPipelineError = (state: RootState) => state.reporting.detail.salesPipeline.error;

export const selectSupplierSummarySlice = (state: RootState) => state.reporting.detail.supplierSummary;

export const selectSupplierSummary = (state: RootState) => state.reporting.detail.supplierSummary.data;

export const selectSupplierSummaryLoading = (state: RootState) => state.reporting.detail.supplierSummary.loading;

export const selectSupplierSummaryError = (state: RootState) => state.reporting.detail.supplierSummary.error;

export const selectSupplierPerformanceSlice = (state: RootState) => state.reporting.detail.supplierPerformance;

export const selectSupplierPerformance = (state: RootState) => state.reporting.detail.supplierPerformance.data;

export const selectSupplierPerformanceLoading = (state: RootState) => state.reporting.detail.supplierPerformance.loading;

export const selectSupplierPerformanceError = (state: RootState) => state.reporting.detail.supplierPerformance.error;

export const selectAnyDetailLoading = (state: RootState): boolean => {
    const d = state.reporting.detail;
    return Boolean(
        d.movements.loading ||
        d.movementsSummary.loading ||
        d.salesSummary.loading ||
        d.salesPipeline.loading ||
        d.supplierSummary.loading ||
        d.supplierPerformance.loading
    );
};

export const selectAnyDetailError = (state: RootState): boolean => {
    const d = state.reporting.detail;
    return Boolean(
        d.movements.error ||
        d.movementsSummary.error ||
        d.salesSummary.error ||
        d.salesPipeline.error ||
        d.supplierSummary.error ||
        d.supplierPerformance.error
    );
};