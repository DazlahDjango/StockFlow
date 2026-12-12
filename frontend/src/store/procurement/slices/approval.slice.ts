import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { approvalService } from "@/services/procurement";
import type { Approval, ApprovalDecisionInput, ApprovalFilters, ApprovalListItem } from "@/types/procurement";
import type { ProcurementListState, ProcurementDetailState, ProcurementMutationState, ProcurementSliceError } from "../types";

interface ApprovalState {
    list: ProcurementListState<ApprovalListItem>;
    detail: ProcurementDetailState<Approval>;
    mutation: ProcurementMutationState;
}

const initialList: ProcurementListState<ApprovalListItem> = { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null };
const initialDetail: ProcurementDetailState<Approval> = { item: null, loading: false, error: null };
const initialMutation: ProcurementMutationState = { loading: false, error: null, lastCompletedAt: null };
const initialState: ApprovalState = { list: initialList, detail: initialDetail, mutation: initialMutation };

const toSliceError = (error: unknown): ProcurementSliceError => {
    if (error && typeof error === "object" && "code" in error && "message" in error) {
        const candidate = error as { code: string; message: string; status?: number; details?: Array<{ field?: string; message: string; code?: string }> };
        return { code: candidate.code, message: candidate.message, status: candidate.status ?? 0, details: candidate.details ?? [] };
    }
    return { code: "procurement_unknown_error", message: "An unexpected procurement error occurred.", status: 0, details: [] };
};

export const fetchApprovalsThunk = createAsyncThunk("procurement/approvals/fetchList", async (args: { tenantSlug: string; filters?: ApprovalFilters }, { rejectWithValue }) => {
    try { return await approvalService.list(args.tenantSlug, args.filters); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const fetchApprovalDetailThunk = createAsyncThunk("procurement/approvals/fetchDetail", async (args: { tenantSlug: string; approvalId: number | string }, { rejectWithValue }) => {
    try { return await approvalService.get(args.tenantSlug, args.approvalId); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const decideApprovalThunk = createAsyncThunk("procurement/approvals/decide", async (args: { tenantSlug: string; approvalId: number | string; payload: ApprovalDecisionInput }, { rejectWithValue }) => {
    try { return await approvalService.decide(args.tenantSlug, args.approvalId, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

const approvalSlice = createSlice({
    name: "procurement/approvals",
    initialState,
    reducers: {
        resetApprovalState: () => initialState,
        resetApprovalDetail: (state) => { state.detail = initialDetail; },
        clearApprovalError: (state) => { state.list.error = null; state.detail.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchApprovalsThunk.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchApprovalsThunk.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = action.payload.pagination.page ?? 1;
                state.list.pageSize = action.payload.pagination.page_size ?? 25;
                state.list.totalCount = action.payload.pagination.total_count ?? action.payload.pagination.count ?? 0;
                state.list.totalPages = action.payload.pagination.total_pages ?? 0;
                state.list.next = action.payload.pagination.next ?? null;
                state.list.previous = action.payload.pagination.previous ?? null;
            })
            .addCase(fetchApprovalsThunk.rejected, (state, action) => { state.list.loading = false; state.list.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); })
            .addCase(fetchApprovalDetailThunk.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchApprovalDetailThunk.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchApprovalDetailThunk.rejected, (state, action) => { state.detail.loading = false; state.detail.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); })
            .addCase(decideApprovalThunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
            .addCase(decideApprovalThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.detail.item = action.payload;
                state.list.items = state.list.items.map((item) => (item.id === action.payload.id ? { ...item, ...action.payload } : item));
            })
            .addCase(decideApprovalThunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
    },
});

export const { resetApprovalState, resetApprovalDetail, clearApprovalError } = approvalSlice.actions;
export const approvalReducer = approvalSlice.reducer;
export type { ApprovalState };