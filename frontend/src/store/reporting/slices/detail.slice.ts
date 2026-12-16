// frontend/src/store/reporting/slices/detail.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { detailService } from "@/services/reporting";
import type {
    MovementHistoryParams,
    MovementHistoryRow,
    MovementSummaryData,
    MovementSummaryParams,
    SalesPipelineData,
    SalesSummaryData,
    SalesSummaryParams,
    SupplierPerformanceData,
    SupplierPerformanceParams,
    SupplierSummaryData,
} from "@/types/reporting";

interface LoadableState<T> {
    data: T | null;
    loading: boolean;
    error: string | null;
}

export interface DetailState {
    movements: { items: MovementHistoryRow[]; loading: boolean; error: string | null };
    movementsSummary: LoadableState<MovementSummaryData>;
    salesSummary: LoadableState<SalesSummaryData>;
    salesPipeline: LoadableState<SalesPipelineData>;
    supplierSummary: LoadableState<SupplierSummaryData>;
    supplierPerformance: LoadableState<SupplierPerformanceData>;
}

const initialLoadable = <T>(): LoadableState<T> => ({ data: null, loading: false, error: null });

const initialState: DetailState = {
    movements: { items: [], loading: false, error: null },
    movementsSummary: initialLoadable<MovementSummaryData>(),
    salesSummary: initialLoadable<SalesSummaryData>(),
    salesPipeline: initialLoadable<SalesPipelineData>(),
    supplierSummary: initialLoadable<SupplierSummaryData>(),
    supplierPerformance: initialLoadable<SupplierPerformanceData>(),
};

const toErrorMessage = (error: unknown): string => {
    if (error && typeof error === "object" && "message" in error) return String((error as { message?: string }).message ?? "Request failed.");
    return "Request failed.";
};

export const fetchMovements = createAsyncThunk(
    "reporting/detail/fetchMovements",
    async ({ slug, params }: { slug: string; params?: MovementHistoryParams }, { rejectWithValue }) => {
        try { return await detailService.getMovements(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchMovementsSummary = createAsyncThunk(
    "reporting/detail/fetchMovementsSummary",
    async ({ slug, params }: { slug: string; params?: MovementSummaryParams }, { rejectWithValue }) => {
        try { return await detailService.getMovementsSummary(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchSalesSummary = createAsyncThunk(
    "reporting/detail/fetchSalesSummary",
    async ({ slug, params }: { slug: string; params?: SalesSummaryParams }, { rejectWithValue }) => {
        try { return await detailService.getSalesSummary(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchSalesPipeline = createAsyncThunk(
    "reporting/detail/fetchSalesPipeline",
    async ({ slug, params }: { slug: string; params?: SalesSummaryParams }, { rejectWithValue }) => {
        try { return await detailService.getSalesPipeline(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchSupplierSummary = createAsyncThunk(
    "reporting/detail/fetchSupplierSummary",
    async ({ slug, params }: { slug: string; params?: { days?: number } }, { rejectWithValue }) => {
        try { return await detailService.getSupplierSummary(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

export const fetchSupplierPerformance = createAsyncThunk(
    "reporting/detail/fetchSupplierPerformance",
    async ({ slug, params }: { slug: string; params?: SupplierPerformanceParams }, { rejectWithValue }) => {
        try { return await detailService.getSupplierPerformance(slug, params); }
        catch (error) { return rejectWithValue(toErrorMessage(error)); }
    }
);

const detailSlice = createSlice({
    name: "reporting/detail",
    initialState,
    reducers: {
        clearDetailErrors(state) {
            state.movements.error = null;
            state.movementsSummary.error = null;
            state.salesSummary.error = null;
            state.salesPipeline.error = null;
            state.supplierSummary.error = null;
            state.supplierPerformance.error = null;
        },
        resetDetail() { return initialState; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchMovements.pending, (state) => { state.movements.loading = true; state.movements.error = null; })
            .addCase(fetchMovements.fulfilled, (state, action) => { state.movements.loading = false; state.movements.items = action.payload; })
            .addCase(fetchMovements.rejected, (state, action) => { state.movements.loading = false; state.movements.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchMovementsSummary.pending, (state) => { state.movementsSummary.loading = true; state.movementsSummary.error = null; })
            .addCase(fetchMovementsSummary.fulfilled, (state, action) => { state.movementsSummary.loading = false; state.movementsSummary.data = action.payload; })
            .addCase(fetchMovementsSummary.rejected, (state, action) => { state.movementsSummary.loading = false; state.movementsSummary.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchSalesSummary.pending, (state) => { state.salesSummary.loading = true; state.salesSummary.error = null; })
            .addCase(fetchSalesSummary.fulfilled, (state, action) => { state.salesSummary.loading = false; state.salesSummary.data = action.payload; })
            .addCase(fetchSalesSummary.rejected, (state, action) => { state.salesSummary.loading = false; state.salesSummary.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchSalesPipeline.pending, (state) => { state.salesPipeline.loading = true; state.salesPipeline.error = null; })
            .addCase(fetchSalesPipeline.fulfilled, (state, action) => { state.salesPipeline.loading = false; state.salesPipeline.data = action.payload; })
            .addCase(fetchSalesPipeline.rejected, (state, action) => { state.salesPipeline.loading = false; state.salesPipeline.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchSupplierSummary.pending, (state) => { state.supplierSummary.loading = true; state.supplierSummary.error = null; })
            .addCase(fetchSupplierSummary.fulfilled, (state, action) => { state.supplierSummary.loading = false; state.supplierSummary.data = action.payload; })
            .addCase(fetchSupplierSummary.rejected, (state, action) => { state.supplierSummary.loading = false; state.supplierSummary.error = (action.payload as string) ?? "Failed."; })
            .addCase(fetchSupplierPerformance.pending, (state) => { state.supplierPerformance.loading = true; state.supplierPerformance.error = null; })
            .addCase(fetchSupplierPerformance.fulfilled, (state, action) => { state.supplierPerformance.loading = false; state.supplierPerformance.data = action.payload; })
            .addCase(fetchSupplierPerformance.rejected, (state, action) => { state.supplierPerformance.loading = false; state.supplierPerformance.error = (action.payload as string) ?? "Failed."; });
    },
});

export const { clearDetailErrors, resetDetail } = detailSlice.actions;
export const detailReducer = detailSlice.reducer;
export const detailActions = detailSlice.actions;
export default detailSlice.reducer;