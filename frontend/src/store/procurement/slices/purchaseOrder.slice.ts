import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { purchaseOrderService } from "@/services/procurement";
import type {
    PurchaseOrder,
    PurchaseOrderApproveInput,
    PurchaseOrderCancelInput,
    PurchaseOrderFilters,
    PurchaseOrderInput,
    PurchaseOrderListItem,
    PurchaseOrderRejectInput,
    PurchaseOrderUpdateInput,
} from "@/types/procurement";
import type { ProcurementListState, ProcurementDetailState, ProcurementMutationState, ProcurementSliceError } from "../types";

interface PurchaseOrderState {
    list: ProcurementListState<PurchaseOrderListItem>;
    detail: ProcurementDetailState<PurchaseOrder>;
    mutation: ProcurementMutationState;
}

const initialList: ProcurementListState<PurchaseOrderListItem> = {
    items: [],
    page: 1,
    pageSize: 25,
    totalCount: 0,
    totalPages: 0,
    next: null,
    previous: null,
    loading: false,
    error: null,
};

const initialDetail: ProcurementDetailState<PurchaseOrder> = { item: null, loading: false, error: null };
const initialMutation: ProcurementMutationState = { loading: false, error: null, lastCompletedAt: null };

const initialState: PurchaseOrderState = { list: initialList, detail: initialDetail, mutation: initialMutation };

const toSliceError = (error: unknown): ProcurementSliceError => {
    if (error && typeof error === "object" && "code" in error && "message" in error) {
        const candidate = error as { code: string; message: string; status?: number; details?: Array<{ field?: string; message: string; code?: string }> };
        return { code: candidate.code, message: candidate.message, status: candidate.status ?? 0, details: candidate.details ?? [] };
    }
    return { code: "procurement_unknown_error", message: "An unexpected procurement error occurred.", status: 0, details: [] };
};

export const fetchPurchaseOrdersThunk = createAsyncThunk(
    "procurement/purchaseOrders/fetchList",
    async (args: { tenantSlug: string; filters?: PurchaseOrderFilters }, { rejectWithValue }) => {
        try { return await purchaseOrderService.list(args.tenantSlug, args.filters); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const fetchPurchaseOrderDetailThunk = createAsyncThunk(
    "procurement/purchaseOrders/fetchDetail",
    async (args: { tenantSlug: string; orderId: number | string }, { rejectWithValue }) => {
        try { return await purchaseOrderService.get(args.tenantSlug, args.orderId); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const createPurchaseOrderThunk = createAsyncThunk(
    "procurement/purchaseOrders/create",
    async (args: { tenantSlug: string; payload: PurchaseOrderInput }, { rejectWithValue }) => {
        try { return await purchaseOrderService.create(args.tenantSlug, args.payload); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const updatePurchaseOrderThunk = createAsyncThunk(
    "procurement/purchaseOrders/update",
    async (args: { tenantSlug: string; orderId: number | string; payload: PurchaseOrderUpdateInput }, { rejectWithValue }) => {
        try { return await purchaseOrderService.update(args.tenantSlug, args.orderId, args.payload); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const deletePurchaseOrderThunk = createAsyncThunk(
    "procurement/purchaseOrders/delete",
    async (args: { tenantSlug: string; orderId: number | string }, { rejectWithValue }) => {
        try { await purchaseOrderService.delete(args.tenantSlug, args.orderId); return args.orderId; }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const submitPurchaseOrderThunk = createAsyncThunk(
    "procurement/purchaseOrders/submit",
    async (args: { tenantSlug: string; orderId: number | string }, { rejectWithValue }) => {
        try { return await purchaseOrderService.submit(args.tenantSlug, args.orderId); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const approvePurchaseOrderThunk = createAsyncThunk(
    "procurement/purchaseOrders/approve",
    async (args: { tenantSlug: string; orderId: number | string; payload?: PurchaseOrderApproveInput }, { rejectWithValue }) => {
        try { return await purchaseOrderService.approve(args.tenantSlug, args.orderId, args.payload ?? {}); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const rejectPurchaseOrderThunk = createAsyncThunk(
    "procurement/purchaseOrders/reject",
    async (args: { tenantSlug: string; orderId: number | string; payload: PurchaseOrderRejectInput }, { rejectWithValue }) => {
        try { return await purchaseOrderService.reject(args.tenantSlug, args.orderId, args.payload); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const cancelPurchaseOrderThunk = createAsyncThunk(
    "procurement/purchaseOrders/cancel",
    async (args: { tenantSlug: string; orderId: number | string; payload: PurchaseOrderCancelInput }, { rejectWithValue }) => {
        try { return await purchaseOrderService.cancel(args.tenantSlug, args.orderId, args.payload); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

export const closePurchaseOrderThunk = createAsyncThunk(
    "procurement/purchaseOrders/close",
    async (args: { tenantSlug: string; orderId: number | string }, { rejectWithValue }) => {
        try { return await purchaseOrderService.close(args.tenantSlug, args.orderId); }
        catch (error) { return rejectWithValue(toSliceError(error)); }
    },
);

const purchaseOrderSlice = createSlice({
    name: "procurement/purchaseOrders",
    initialState,
    reducers: {
        resetPurchaseOrderState: () => initialState,
        resetPurchaseOrderDetail: (state) => { state.detail = initialDetail; },
        clearPurchaseOrderError: (state) => { state.list.error = null; state.detail.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchPurchaseOrdersThunk.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchPurchaseOrdersThunk.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = action.payload.pagination.page ?? 1;
                state.list.pageSize = action.payload.pagination.page_size ?? 25;
                state.list.totalCount = action.payload.pagination.total_count ?? action.payload.pagination.count ?? 0;
                state.list.totalPages = action.payload.pagination.total_pages ?? 0;
                state.list.next = action.payload.pagination.next ?? null;
                state.list.previous = action.payload.pagination.previous ?? null;
            })
            .addCase(fetchPurchaseOrdersThunk.rejected, (state, action) => { state.list.loading = false; state.list.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); })
            .addCase(fetchPurchaseOrderDetailThunk.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchPurchaseOrderDetailThunk.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchPurchaseOrderDetailThunk.rejected, (state, action) => { state.detail.loading = false; state.detail.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });

        const mutationThunks = [
            { thunk: createPurchaseOrderThunk, mode: "create" as const },
            { thunk: updatePurchaseOrderThunk, mode: "update" as const },
            { thunk: submitPurchaseOrderThunk, mode: "update" as const },
            { thunk: approvePurchaseOrderThunk, mode: "update" as const },
            { thunk: rejectPurchaseOrderThunk, mode: "update" as const },
            { thunk: cancelPurchaseOrderThunk, mode: "update" as const },
            { thunk: closePurchaseOrderThunk, mode: "update" as const },
        ];

        for (const entry of mutationThunks) {
            builder
                .addCase(entry.thunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
                .addCase(entry.thunk.fulfilled, (state, action) => {
                    state.mutation.loading = false;
                    state.mutation.lastCompletedAt = new Date().toISOString();
                    const payload = action.payload as PurchaseOrder;
                    state.detail.item = payload;
                    state.list.items = state.list.items.map((item) => (item.id === payload.id ? { ...item, ...payload } : item));
                })
                .addCase(entry.thunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
        }

        builder
            .addCase(deletePurchaseOrderThunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
            .addCase(deletePurchaseOrderThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.list.items = state.list.items.filter((item) => item.id !== action.payload);
                if (state.detail.item && state.detail.item.id === action.payload) {
                    state.detail.item = null;
                }
            })
            .addCase(deletePurchaseOrderThunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
    },
});

export const { resetPurchaseOrderState, resetPurchaseOrderDetail, clearPurchaseOrderError } = purchaseOrderSlice.actions;
export const purchaseOrderReducer = purchaseOrderSlice.reducer;
export type { PurchaseOrderState };