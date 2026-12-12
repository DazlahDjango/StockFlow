import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { supplierOrderReferenceService } from "@/services/procurement";
import type {
    SupplierOrderReference,
    SupplierOrderReferenceFilters,
    SupplierOrderReferenceInput,
    SupplierOrderReferenceUpdateInput,
} from "@/types/procurement";
import type { ProcurementListState, ProcurementDetailState, ProcurementMutationState, ProcurementSliceError } from "../types";

interface SupplierOrderReferenceState {
    list: ProcurementListState<SupplierOrderReference>;
    detail: ProcurementDetailState<SupplierOrderReference>;
    mutation: ProcurementMutationState;
}

const initialList: ProcurementListState<SupplierOrderReference> = { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null };
const initialDetail: ProcurementDetailState<SupplierOrderReference> = { item: null, loading: false, error: null };
const initialMutation: ProcurementMutationState = { loading: false, error: null, lastCompletedAt: null };
const initialState: SupplierOrderReferenceState = { list: initialList, detail: initialDetail, mutation: initialMutation };

const toSliceError = (error: unknown): ProcurementSliceError => {
    if (error && typeof error === "object" && "code" in error && "message" in error) {
        const candidate = error as { code: string; message: string; status?: number; details?: Array<{ field?: string; message: string; code?: string }> };
        return { code: candidate.code, message: candidate.message, status: candidate.status ?? 0, details: candidate.details ?? [] };
    }
    return { code: "procurement_unknown_error", message: "An unexpected procurement error occurred.", status: 0, details: [] };
};

export const fetchSupplierReferencesThunk = createAsyncThunk("procurement/supplierReferences/fetchList", async (args: { tenantSlug: string; filters?: SupplierOrderReferenceFilters }, { rejectWithValue }) => {
    try { return await supplierOrderReferenceService.list(args.tenantSlug, args.filters); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const fetchSupplierReferenceDetailThunk = createAsyncThunk("procurement/supplierReferences/fetchDetail", async (args: { tenantSlug: string; referenceId: number | string }, { rejectWithValue }) => {
    try { return await supplierOrderReferenceService.get(args.tenantSlug, args.referenceId); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const createSupplierReferenceThunk = createAsyncThunk("procurement/supplierReferences/create", async (args: { tenantSlug: string; payload: SupplierOrderReferenceInput }, { rejectWithValue }) => {
    try { return await supplierOrderReferenceService.create(args.tenantSlug, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const updateSupplierReferenceThunk = createAsyncThunk("procurement/supplierReferences/update", async (args: { tenantSlug: string; referenceId: number | string; payload: SupplierOrderReferenceUpdateInput }, { rejectWithValue }) => {
    try { return await supplierOrderReferenceService.update(args.tenantSlug, args.referenceId, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const deleteSupplierReferenceThunk = createAsyncThunk("procurement/supplierReferences/delete", async (args: { tenantSlug: string; referenceId: number | string }, { rejectWithValue }) => {
    try { await supplierOrderReferenceService.delete(args.tenantSlug, args.referenceId); return args.referenceId; } catch (error) { return rejectWithValue(toSliceError(error)); }
});

const supplierReferenceSlice = createSlice({
    name: "procurement/supplierReferences",
    initialState,
    reducers: {
        resetSupplierReferenceState: () => initialState,
        resetSupplierReferenceDetail: (state) => { state.detail = initialDetail; },
        clearSupplierReferenceError: (state) => { state.list.error = null; state.detail.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchSupplierReferencesThunk.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchSupplierReferencesThunk.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = action.payload.pagination.page ?? 1;
                state.list.pageSize = action.payload.pagination.page_size ?? 25;
                state.list.totalCount = action.payload.pagination.total_count ?? action.payload.pagination.count ?? 0;
                state.list.totalPages = action.payload.pagination.total_pages ?? 0;
                state.list.next = action.payload.pagination.next ?? null;
                state.list.previous = action.payload.pagination.previous ?? null;
            })
            .addCase(fetchSupplierReferencesThunk.rejected, (state, action) => { state.list.loading = false; state.list.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); })
            .addCase(fetchSupplierReferenceDetailThunk.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchSupplierReferenceDetailThunk.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchSupplierReferenceDetailThunk.rejected, (state, action) => { state.detail.loading = false; state.detail.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });

        const mutationThunks = [createSupplierReferenceThunk, updateSupplierReferenceThunk];
        for (const thunk of mutationThunks) {
            builder
                .addCase(thunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
                .addCase(thunk.fulfilled, (state, action) => {
                    state.mutation.loading = false;
                    state.mutation.lastCompletedAt = new Date().toISOString();
                    const payload = action.payload as SupplierOrderReference;
                    state.detail.item = payload;
                    state.list.items = state.list.items.map((item) => (item.id === payload.id ? { ...item, ...payload } : item));
                })
                .addCase(thunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
        }

        builder
            .addCase(deleteSupplierReferenceThunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
            .addCase(deleteSupplierReferenceThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.list.items = state.list.items.filter((item) => item.id !== action.payload);
                if (state.detail.item && state.detail.item.id === action.payload) {
                    state.detail.item = null;
                }
            })
            .addCase(deleteSupplierReferenceThunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
    },
});

export const { resetSupplierReferenceState, resetSupplierReferenceDetail, clearSupplierReferenceError } = supplierReferenceSlice.actions;
export const supplierReferenceReducer = supplierReferenceSlice.reducer;
export type { SupplierOrderReferenceState };