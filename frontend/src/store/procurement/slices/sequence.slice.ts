import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { sequenceService } from "@/services/procurement";
import type { Sequence, SequenceFilters, SequenceInput, SequenceUpdateInput } from "@/types/procurement";
import type { ProcurementListState, ProcurementDetailState, ProcurementMutationState, ProcurementSliceError } from "../types";

interface SequenceState {
    list: ProcurementListState<Sequence>;
    detail: ProcurementDetailState<Sequence>;
    mutation: ProcurementMutationState;
}

const initialList: ProcurementListState<Sequence> = { items: [], page: 1, pageSize: 25, totalCount: 0, totalPages: 0, next: null, previous: null, loading: false, error: null };
const initialDetail: ProcurementDetailState<Sequence> = { item: null, loading: false, error: null };
const initialMutation: ProcurementMutationState = { loading: false, error: null, lastCompletedAt: null };
const initialState: SequenceState = { list: initialList, detail: initialDetail, mutation: initialMutation };

const toSliceError = (error: unknown): ProcurementSliceError => {
    if (error && typeof error === "object" && "code" in error && "message" in error) {
        const candidate = error as { code: string; message: string; status?: number; details?: Array<{ field?: string; message: string; code?: string }> };
        return { code: candidate.code, message: candidate.message, status: candidate.status ?? 0, details: candidate.details ?? [] };
    }
    return { code: "procurement_unknown_error", message: "An unexpected procurement error occurred.", status: 0, details: [] };
};

export const fetchSequencesThunk = createAsyncThunk("procurement/sequences/fetchList", async (args: { tenantSlug: string; filters?: SequenceFilters }, { rejectWithValue }) => {
    try { return await sequenceService.list(args.tenantSlug, args.filters); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const fetchSequenceDetailThunk = createAsyncThunk("procurement/sequences/fetchDetail", async (args: { tenantSlug: string; sequenceId: number | string }, { rejectWithValue }) => {
    try { return await sequenceService.get(args.tenantSlug, args.sequenceId); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const createSequenceThunk = createAsyncThunk("procurement/sequences/create", async (args: { tenantSlug: string; payload: SequenceInput }, { rejectWithValue }) => {
    try { return await sequenceService.create(args.tenantSlug, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const updateSequenceThunk = createAsyncThunk("procurement/sequences/update", async (args: { tenantSlug: string; sequenceId: number | string; payload: SequenceUpdateInput }, { rejectWithValue }) => {
    try { return await sequenceService.update(args.tenantSlug, args.sequenceId, args.payload); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const deleteSequenceThunk = createAsyncThunk("procurement/sequences/delete", async (args: { tenantSlug: string; sequenceId: number | string }, { rejectWithValue }) => {
    try { await sequenceService.delete(args.tenantSlug, args.sequenceId); return args.sequenceId; } catch (error) { return rejectWithValue(toSliceError(error)); }
});

export const resetSequenceThunk = createAsyncThunk("procurement/sequences/reset", async (args: { tenantSlug: string; sequenceId: number | string }, { rejectWithValue }) => {
    try { return await sequenceService.reset(args.tenantSlug, args.sequenceId); } catch (error) { return rejectWithValue(toSliceError(error)); }
});

const sequenceSlice = createSlice({
    name: "procurement/sequences",
    initialState,
    reducers: {
        resetSequenceState: () => initialState,
        resetSequenceDetail: (state) => { state.detail = initialDetail; },
        clearSequenceError: (state) => { state.list.error = null; state.detail.error = null; state.mutation.error = null; },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchSequencesThunk.pending, (state) => { state.list.loading = true; state.list.error = null; })
            .addCase(fetchSequencesThunk.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = action.payload.pagination.page ?? 1;
                state.list.pageSize = action.payload.pagination.page_size ?? 25;
                state.list.totalCount = action.payload.pagination.total_count ?? action.payload.pagination.count ?? 0;
                state.list.totalPages = action.payload.pagination.total_pages ?? 0;
                state.list.next = action.payload.pagination.next ?? null;
                state.list.previous = action.payload.pagination.previous ?? null;
            })
            .addCase(fetchSequencesThunk.rejected, (state, action) => { state.list.loading = false; state.list.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); })
            .addCase(fetchSequenceDetailThunk.pending, (state) => { state.detail.loading = true; state.detail.error = null; })
            .addCase(fetchSequenceDetailThunk.fulfilled, (state, action) => { state.detail.loading = false; state.detail.item = action.payload; })
            .addCase(fetchSequenceDetailThunk.rejected, (state, action) => { state.detail.loading = false; state.detail.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });

        const mutationThunks = [createSequenceThunk, updateSequenceThunk, resetSequenceThunk];
        for (const thunk of mutationThunks) {
            builder
                .addCase(thunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
                .addCase(thunk.fulfilled, (state, action) => {
                    state.mutation.loading = false;
                    state.mutation.lastCompletedAt = new Date().toISOString();
                    const payload = action.payload as Sequence;
                    state.detail.item = payload;
                    state.list.items = state.list.items.map((item) => (item.id === payload.id ? { ...item, ...payload } : item));
                })
                .addCase(thunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
        }

        builder
            .addCase(deleteSequenceThunk.pending, (state) => { state.mutation.loading = true; state.mutation.error = null; })
            .addCase(deleteSequenceThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.list.items = state.list.items.filter((item) => item.id !== action.payload);
                if (state.detail.item && state.detail.item.id === action.payload) {
                    state.detail.item = null;
                }
            })
            .addCase(deleteSequenceThunk.rejected, (state, action) => { state.mutation.loading = false; state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null); });
    },
});

export const { resetSequenceState, resetSequenceDetail, clearSequenceError } = sequenceSlice.actions;
export const sequenceReducer = sequenceSlice.reducer;
export type { SequenceState };