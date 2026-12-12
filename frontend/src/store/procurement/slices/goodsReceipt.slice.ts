import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { goodsReceiptService } from "@/services/procurement";
import type {
    GoodsReceipt,
    GoodsReceiptCancelInput,
    GoodsReceiptFilters,
    GoodsReceiptInput,
    GoodsReceiptListItem,
    GoodsReceiptReverseInput,
    GoodsReceiptUpdateInput,
} from "@/types/procurement";
import type { ProcurementListState, ProcurementDetailState, ProcurementMutationState, ProcurementSliceError } from "../types";

interface GoodsReceiptState {
    list: ProcurementListState<GoodsReceiptListItem>;
    detail: ProcurementDetailState<GoodsReceipt>;
    mutation: ProcurementMutationState;
}

const initialList: ProcurementListState<GoodsReceiptListItem> = { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null };
const initialDetail: ProcurementDetailState<GoodsReceipt> = { item: null, loading: false, error: null };
const initialMutation: ProcurementMutationState = { loading: false, error: null, lastCompletedAt: null };

const initialState: GoodsReceiptState = { list: initialList, detail: initialDetail, mutation: initialMutation };

const toSliceError = (error: unknown): ProcurementSliceError => {
    if (error && typeof error === "object" && "code" in error && "message" in error) {
        const candidate = error as { code: string; message: string; status?: number; details?: Array<{ field?: string; message: string; code?: string }> };
        return { code: candidate.code, message: candidate.message, status: candidate.status ?? 0, details: candidate.details ?? [] };
    }
    return { code: "procurement_unknown_error", message: "An unexpected procurement error occurred.", status: 0, details: [] };
};

export const fetchGoodsReceiptsThunk = createAsyncThunk("procurement/goodsReceipts/fetchList", async (args: { tenantSlug: string; filters?: GoodsReceiptFilters }, { rejectWithValue }) => {
    try { return await goodsReceiptService.list(args.tenantSlug, args.filters); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const fetchGoodsReceiptDetailThunk = createAsyncThunk("procurement/goodsReceipts/fetchDetail", async (args: { tenantSlug: string; receiptId: number | string }, { rejectWithValue }) => {
    try { return await goodsReceiptService.get(args.tenantSlug, args.receiptId); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const createGoodsReceiptThunk = createAsyncThunk("procurement/goodsReceipts/create", async (args: { tenantSlug: string; payload: GoodsReceiptInput }, { rejectWithValue }) => {
    try { return await goodsReceiptService.create(args.tenantSlug, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const updateGoodsReceiptThunk = createAsyncThunk("procurement/goodsReceipts/update", async (args: { tenantSlug: string; receiptId: number | string; payload: GoodsReceiptUpdateInput }, { rejectWithValue }) => {
    try { return await goodsReceiptService.update(args.tenantSlug, args.receiptId, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const deleteGoodsReceiptThunk = createAsyncThunk("procurement/goodsReceipts/delete", async (args: { tenantSlug: string; receiptId: number | string }, { rejectWithValue }) => {
    try { await goodsReceiptService.delete(args.tenantSlug, args.receiptId); return args.receiptId; } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const postGoodsReceiptThunk = createAsyncThunk("procurement/goodsReceipts/post", async (args: { tenantSlug: string; receiptId: number | string }, { rejectWithValue }) => {
    try { return await goodsReceiptService.post(args.tenantSlug, args.receiptId); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const cancelGoodsReceiptThunk = createAsyncThunk("procurement/goodsReceipts/cancel", async (args: { tenantSlug: string; receiptId: number | string; payload: GoodsReceiptCancelInput }, { rejectWithValue }) => {
    try { return await goodsReceiptService.cancel(args.tenantSlug, args.receiptId, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const reverseGoodsReceiptThunk = createAsyncThunk("procurement/goodsReceipts/reverse", async (args: { tenantSlug: string; receiptId: number | string; payload: GoodsReceiptReverseInput }, { rejectWithValue }) => {
    try { return await goodsReceiptService.reverse(args.tenantSlug, args.receiptId, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

const goodsReceiptSlice = createSlice({
    name: "procurement/goodsReceipts",
    initialState,
    reducers: {
        resetGoodsReceiptState: () => initialState,
        resetGoodsReceiptDetail: (state) => { state.detail = initialDetail; },
        clearGoodsReceiptError: (state) => { state.list.error = null; state.detail.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchGoodsReceiptsThunk.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchGoodsReceiptsThunk.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = action.payload.pagination.page ?? 1;
                state.list.pageSize = action.payload.pagination.page_size ?? 25;
                state.list.totalCount = action.payload.pagination.total_count ?? action.payload.pagination.count ?? 0;
                state.list.totalPages = action.payload.pagination.total_pages ?? 0;
                state.list.next = action.payload.pagination.next ?? null;
                state.list.previous = action.payload.pagination.previous ?? null;
            })
            .addCase(fetchGoodsReceiptsThunk.rejected, (state, action) => { state.list.loading = false; state.list.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); })
            .addCase(fetchGoodsReceiptDetailThunk.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchGoodsReceiptDetailThunk.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchGoodsReceiptDetailThunk.rejected, (state, action) => { state.detail.loading = false; state.detail.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });

        const mutationThunks = [createGoodsReceiptThunk, updateGoodsReceiptThunk, postGoodsReceiptThunk, cancelGoodsReceiptThunk, reverseGoodsReceiptThunk];
        for (const thunk of mutationThunks) {
            builder
                .addCase(thunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
                .addCase(thunk.fulfilled, (state, action) => {
                    state.mutation.loading = false;
                    state.mutation.lastCompletedAt = new Date().toISOString();
                    const payload = action.payload as GoodsReceipt;
                    state.detail.item = payload;
                    state.list.items = state.list.items.map((item) => (item.id === payload.id ? { ...item, ...payload } : item));
                })
                .addCase(thunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
        }

        builder
            .addCase(deleteGoodsReceiptThunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
            .addCase(deleteGoodsReceiptThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.list.items = state.list.items.filter((item) => item.id !== action.payload);
                if (state.detail.item && state.detail.item.id === action.payload) {
                    state.detail.item = null;
                }
            })
            .addCase(deleteGoodsReceiptThunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
    },
});

export const { resetGoodsReceiptState, resetGoodsReceiptDetail, clearGoodsReceiptError } = goodsReceiptSlice.actions;
export const goodsReceiptReducer = goodsReceiptSlice.reducer;
export type { GoodsReceiptState };