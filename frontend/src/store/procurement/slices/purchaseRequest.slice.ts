import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { purchaseRequestService } from "@/services/procurement";
import type {
    PurchaseRequest,
    PurchaseRequestCancelInput,
    PurchaseRequestConvertInput,
    PurchaseRequestFilters,
    PurchaseRequestInput,
    PurchaseRequestListItem,
    PurchaseRequestUpdateInput,
} from "@/types/procurement";
import type { ProcurementListState, ProcurementDetailState, ProcurementMutationState, ProcurementSliceError } from "../types";

interface PurchaseRequestState {
    list: ProcurementListState<PurchaseRequestListItem>;
    detail: ProcurementDetailState<PurchaseRequest>;
    mutation: ProcurementMutationState;
}

const initialList: ProcurementListState<PurchaseRequestListItem> = {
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

const initialDetail: ProcurementDetailState<PurchaseRequest> = {
    item: null,
    loading: false,
    error: null,
};

const initialMutation: ProcurementMutationState = {
    loading: false,
    error: null,
    lastCompletedAt: null,
};

const initialState: PurchaseRequestState = {
    list: initialList,
    detail: initialDetail,
    mutation: initialMutation,
};

const toSliceError = (error: unknown): ProcurementSliceError => {
    if (error && typeof error === "object" && "code" in error && "message" in error) {
        const candidate = error as { code: string; message: string; status?: number; details?: Array<{ field?: string; message: string; code?: string }> };
        return { code: candidate.code, message: candidate.message, status: candidate.status ?? 0, details: candidate.details ?? [] };
    }
    return { code: "procurement_unknown_error", message: "An unexpected procurement error occurred.", status: 0, details: [] };
};

export const fetchPurchaseRequestsThunk = createAsyncThunk(
    "procurement/purchaseRequests/fetchList",
    async (args: { tenantSlug: string; filters?: PurchaseRequestFilters }, { rejectWithValue }) => {
        try {
            return await purchaseRequestService.list(args.tenantSlug, args.filters);
        } catch (error) {
            return rejectWithValue(toSliceError(error));
        }
    },
);

export const fetchPurchaseRequestDetailThunk = createAsyncThunk(
    "procurement/purchaseRequests/fetchDetail",
    async (args: { tenantSlug: string; requestId: number | string }, { rejectWithValue }) => {
        try {
            return await purchaseRequestService.get(args.tenantSlug, args.requestId);
        } catch (error) {
            return rejectWithValue(toSliceError(error));
        }
    },
);

export const createPurchaseRequestThunk = createAsyncThunk(
    "procurement/purchaseRequests/create",
    async (args: { tenantSlug: string; payload: PurchaseRequestInput }, { rejectWithValue }) => {
        try {
            return await purchaseRequestService.create(args.tenantSlug, args.payload);
        } catch (error) {
            return rejectWithValue(toSliceError(error));
        }
    },
);

export const updatePurchaseRequestThunk = createAsyncThunk(
    "procurement/purchaseRequests/update",
    async (args: { tenantSlug: string; requestId: number | string; payload: PurchaseRequestUpdateInput }, { rejectWithValue }) => {
        try {
            return await purchaseRequestService.update(args.tenantSlug, args.requestId, args.payload);
        } catch (error) {
            return rejectWithValue(toSliceError(error));
        }
    },
);

export const deletePurchaseRequestThunk = createAsyncThunk(
    "procurement/purchaseRequests/delete",
    async (args: { tenantSlug: string; requestId: number | string }, { rejectWithValue }) => {
        try {
            await purchaseRequestService.delete(args.tenantSlug, args.requestId);
            return args.requestId;
        } catch (error) {
            return rejectWithValue(toSliceError(error));
        }
    },
);

export const submitPurchaseRequestThunk = createAsyncThunk(
    "procurement/purchaseRequests/submit",
    async (args: { tenantSlug: string; requestId: number | string }, { rejectWithValue }) => {
        try {
            return await purchaseRequestService.submit(args.tenantSlug, args.requestId);
        } catch (error) {
            return rejectWithValue(toSliceError(error));
        }
    },
);

export const cancelPurchaseRequestThunk = createAsyncThunk(
    "procurement/purchaseRequests/cancel",
    async (args: { tenantSlug: string; requestId: number | string; payload: PurchaseRequestCancelInput }, { rejectWithValue }) => {
        try {
            return await purchaseRequestService.cancel(args.tenantSlug, args.requestId, args.payload);
        } catch (error) {
            return rejectWithValue(toSliceError(error));
        }
    },
);

export const convertPurchaseRequestThunk = createAsyncThunk(
    "procurement/purchaseRequests/convert",
    async (args: { tenantSlug: string; requestId: number | string; payload: PurchaseRequestConvertInput }, { rejectWithValue }) => {
        try {
            return await purchaseRequestService.convert(args.tenantSlug, args.requestId, args.payload);
        } catch (error) {
            return rejectWithValue(toSliceError(error));
        }
    },
);

const purchaseRequestSlice = createSlice({
    name: "procurement/purchaseRequests",
    initialState,
    reducers: {
        resetPurchaseRequestState: () => initialState,
        resetPurchaseRequestDetail: (state) => {
            state.detail = initialDetail;
        },
        clearPurchaseRequestError: (state) => {
            state.list.error = null;
            state.detail.error = null;
            state.mutation.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchPurchaseRequestsThunk.pending, (state) => {
                state.list.loading = true;
                state.list.error = null;
            })
            .addCase(fetchPurchaseRequestsThunk.fulfilled, (state, action) => {
                state.list.loading = false;
                state.list.items = action.payload.items;
                state.list.page = action.payload.pagination.page ?? 1;
                state.list.pageSize = action.payload.pagination.page_size ?? 25;
                state.list.totalCount = action.payload.pagination.total_count ?? action.payload.pagination.count ?? 0;
                state.list.totalPages = action.payload.pagination.total_pages ?? 0;
                state.list.next = action.payload.pagination.next ?? null;
                state.list.previous = action.payload.pagination.previous ?? null;
            })
            .addCase(fetchPurchaseRequestsThunk.rejected, (state, action) => {
                state.list.loading = false;
                state.list.error = (action.payload as ProcurementSliceError) ?? toSliceError(null);
            })
            .addCase(fetchPurchaseRequestDetailThunk.pending, (state) => {
                state.detail.loading = true;
                state.detail.error = null;
            })
            .addCase(fetchPurchaseRequestDetailThunk.fulfilled, (state, action) => {
                state.detail.loading = false;
                state.detail.item = action.payload;
            })
            .addCase(fetchPurchaseRequestDetailThunk.rejected, (state, action) => {
                state.detail.loading = false;
                state.detail.error = (action.payload as ProcurementSliceError) ?? toSliceError(null);
            })
            .addCase(createPurchaseRequestThunk.pending, (state) => {
                state.mutation.loading = true;
                state.mutation.error = null;
            })
            .addCase(createPurchaseRequestThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.detail.item = action.payload;
                state.list.items = [action.payload as unknown as PurchaseRequestListItem, ...state.list.items];
            })
            .addCase(createPurchaseRequestThunk.rejected, (state, action) => {
                state.mutation.loading = false;
                state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null);
            })
            .addCase(updatePurchaseRequestThunk.pending, (state) => {
                state.mutation.loading = true;
                state.mutation.error = null;
            })
            .addCase(updatePurchaseRequestThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.detail.item = action.payload;
                state.list.items = state.list.items.map((item) => (item.id === action.payload.id ? { ...item, ...action.payload } : item));
            })
            .addCase(updatePurchaseRequestThunk.rejected, (state, action) => {
                state.mutation.loading = false;
                state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null);
            })
            .addCase(deletePurchaseRequestThunk.pending, (state) => {
                state.mutation.loading = true;
                state.mutation.error = null;
            })
            .addCase(deletePurchaseRequestThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.list.items = state.list.items.filter((item) => item.id !== action.payload);
                if (state.detail.item && state.detail.item.id === action.payload) {
                    state.detail.item = null;
                }
            })
            .addCase(deletePurchaseRequestThunk.rejected, (state, action) => {
                state.mutation.loading = false;
                state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null);
            })
            .addCase(submitPurchaseRequestThunk.pending, (state) => {
                state.mutation.loading = true;
                state.mutation.error = null;
            })
            .addCase(submitPurchaseRequestThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.detail.item = action.payload;
                state.list.items = state.list.items.map((item) => (item.id === action.payload.id ? { ...item, status: action.payload.status } : item));
            })
            .addCase(submitPurchaseRequestThunk.rejected, (state, action) => {
                state.mutation.loading = false;
                state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null);
            })
            .addCase(cancelPurchaseRequestThunk.pending, (state) => {
                state.mutation.loading = true;
                state.mutation.error = null;
            })
            .addCase(cancelPurchaseRequestThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                state.detail.item = action.payload;
                state.list.items = state.list.items.map((item) => (item.id === action.payload.id ? { ...item, status: action.payload.status } : item));
            })
            .addCase(cancelPurchaseRequestThunk.rejected, (state, action) => {
                state.mutation.loading = false;
                state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null);
            })
            .addCase(convertPurchaseRequestThunk.pending, (state) => {
                state.mutation.loading = true;
                state.mutation.error = null;
            })
            .addCase(convertPurchaseRequestThunk.fulfilled, (state, action) => {
                state.mutation.loading = false;
                state.mutation.lastCompletedAt = new Date().toISOString();
                if (state.detail.item) {
                    state.detail.item = { ...state.detail.item, status: "converted", converted_order: action.payload.purchase_order_id };
                }
                state.list.items = state.list.items.map((item) => (item.id === state.detail.item?.id ? { ...item, status: "converted" } : item));
            })
            .addCase(convertPurchaseRequestThunk.rejected, (state, action) => {
                state.mutation.loading = false;
                state.mutation.error = (action.payload as ProcurementSliceError) ?? toSliceError(null);
            });
    },
});

export const { resetPurchaseRequestState, resetPurchaseRequestDetail, clearPurchaseRequestError } = purchaseRequestSlice.actions;
export const purchaseRequestReducer = purchaseRequestSlice.reducer;
export type { PurchaseRequestState };