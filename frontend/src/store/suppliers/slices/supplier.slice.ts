// frontend/src/store/suppliers/slices/supplier.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { supplierService } from "@/services/suppliers";
import type { Supplier, SupplierBulkUpdateEntry, SupplierCreatePayload, SupplierFilters, SupplierStatusUpdatePayload, SupplierUpdatePayload, SupplierBlockPayload, SupplierTagPayload, SupplierCapabilityPayload, SupplierMetadataPayload, SupplierCategoryLinkPayload } from "@/types/suppliers";
import type { SupplierState } from "../types";

const initialState: SupplierState = {
    items: [],
    detail: null,
    summary: null,
    filters: {},
    pagination: { count: 0, page: 1, pageSize: 25, pages: 0 },
    loading: false,
    error: null,
    lastUpdated: null,
};

export const fetchSuppliers = createAsyncThunk(
    "suppliers/suppliers/fetchList",
    async ({ tenantSlug, filters, signal }: { tenantSlug: string; filters: SupplierFilters; signal?: AbortSignal }, { rejectWithValue }) => {
        try {
            return await supplierService.list(tenantSlug, filters, { signal });
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const fetchSupplierDetail = createAsyncThunk(
    "suppliers/suppliers/fetchDetail",
    async ({ tenantSlug, id, signal }: { tenantSlug: string; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
        try {
            return await supplierService.get(tenantSlug, id, { signal });
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const fetchSupplierSummary = createAsyncThunk(
    "suppliers/suppliers/fetchSummary",
    async ({ tenantSlug, id, signal }: { tenantSlug: string; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
        try {
            return await supplierService.getSummary(tenantSlug, id, { signal });
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const createSupplier = createAsyncThunk(
    "suppliers/suppliers/create",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: SupplierCreatePayload }, { rejectWithValue }) => {
        try {
            return await supplierService.create(tenantSlug, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const updateSupplier = createAsyncThunk(
    "suppliers/suppliers/update",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierUpdatePayload }, { rejectWithValue }) => {
        try {
            return await supplierService.update(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const deleteSupplier = createAsyncThunk(
    "suppliers/suppliers/delete",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            await supplierService.delete(tenantSlug, id);
            return id;
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const softDeleteSupplier = createAsyncThunk(
    "suppliers/suppliers/softDelete",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            await supplierService.softDelete(tenantSlug, id);
            return id;
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const bulkUpdateSuppliers = createAsyncThunk(
    "suppliers/suppliers/bulkUpdate",
    async ({ tenantSlug, updates }: { tenantSlug: string; updates: SupplierBulkUpdateEntry[] }, { rejectWithValue }) => {
        try {
            return await supplierService.bulkUpdate(tenantSlug, updates);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const activateSupplier = createAsyncThunk(
    "suppliers/suppliers/activate",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            return await supplierService.activate(tenantSlug, id);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const deactivateSupplier = createAsyncThunk(
    "suppliers/suppliers/deactivate",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            return await supplierService.deactivate(tenantSlug, id);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const blockSupplier = createAsyncThunk(
    "suppliers/suppliers/block",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierBlockPayload }, { rejectWithValue }) => {
        try {
            return await supplierService.block(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const unblockSupplier = createAsyncThunk(
    "suppliers/suppliers/unblock",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            return await supplierService.unblock(tenantSlug, id);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const archiveSupplier = createAsyncThunk(
    "suppliers/suppliers/archive",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            return await supplierService.archive(tenantSlug, id);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const restoreSupplier = createAsyncThunk(
    "suppliers/suppliers/restore",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            return await supplierService.restore(tenantSlug, id);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const changeSupplierStatus = createAsyncThunk(
    "suppliers/suppliers/changeStatus",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierStatusUpdatePayload }, { rejectWithValue }) => {
        try {
            return await supplierService.changeStatus(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const setPreferredSupplier = createAsyncThunk(
    "suppliers/suppliers/setPreferred",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            return await supplierService.setPreferred(tenantSlug, id);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const unsetPreferredSupplier = createAsyncThunk(
    "suppliers/suppliers/unsetPreferred",
    async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
        try {
            return await supplierService.unsetPreferred(tenantSlug, id);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const addSupplierCapability = createAsyncThunk(
    "suppliers/suppliers/addCapability",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierCapabilityPayload }, { rejectWithValue }) => {
        try {
            return await supplierService.addCapability(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const removeSupplierCapability = createAsyncThunk(
    "suppliers/suppliers/removeCapability",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierCapabilityPayload }, { rejectWithValue }) => {
        try {
            return await supplierService.removeCapability(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const addSupplierTag = createAsyncThunk(
    "suppliers/suppliers/addTag",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierTagPayload }, { rejectWithValue }) => {
        try {
            return await supplierService.addTag(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const removeSupplierTag = createAsyncThunk(
    "suppliers/suppliers/removeTag",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierTagPayload }, { rejectWithValue }) => {
        try {
            return await supplierService.removeTag(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const setSupplierMetadata = createAsyncThunk(
    "suppliers/suppliers/setMetadata",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierMetadataPayload }, { rejectWithValue }) => {
        try {
            return await supplierService.setMetadata(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const linkSupplierCategories = createAsyncThunk(
    "suppliers/suppliers/linkCategories",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierCategoryLinkPayload }, { rejectWithValue }) => {
        try {
            return await supplierService.linkCategories(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const unlinkSupplierCategories = createAsyncThunk(
    "suppliers/suppliers/unlinkCategories",
    async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierCategoryLinkPayload }, { rejectWithValue }) => {
        try {
            return await supplierService.unlinkCategories(tenantSlug, id, payload);
        } catch (error: unknown) {
            return rejectWithValue((error as Error).message);
        }
    }
);

export const supplierSlice = createSlice({
    name: "suppliers/suppliers",
    initialState,
    reducers: {
        setSupplierFilters: (state, action: PayloadAction<Record<string, unknown>>) => {
            state.filters = action.payload;
        },
        resetSupplierState: () => initialState,
    },
    extraReducers: (builder) => {
        builder.addCase(fetchSuppliers.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchSuppliers.fulfilled, (state, action) => {
            state.loading = false;
            state.items = action.payload.items;
            state.pagination = {
                count: action.payload.pagination.count ?? 0,
                page: action.payload.pagination.page ?? 1,
                pageSize: action.payload.pagination.page_size ?? 25,
                pages: action.payload.pagination.pages ?? 0,
            };
            state.lastUpdated = Date.now();
        });
        builder.addCase(fetchSuppliers.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(fetchSupplierDetail.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchSupplierDetail.fulfilled, (state, action) => { state.loading = false; state.detail = action.payload; state.lastUpdated = Date.now(); });
        builder.addCase(fetchSupplierDetail.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(fetchSupplierSummary.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchSupplierSummary.fulfilled, (state, action) => { state.loading = false; state.summary = action.payload; });
        builder.addCase(fetchSupplierSummary.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        const handleSingleAction = (thunk: any) => {
            builder.addCase(thunk.pending, (state: SupplierState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: SupplierState, action: any) => { state.loading = false; state.detail = action.payload as Supplier; });
            builder.addCase(thunk.rejected, (state: SupplierState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };

        const handleStatusAction = (thunk: any) => {
            builder.addCase(thunk.pending, (state: SupplierState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: SupplierState, action: any) => { state.loading = false; if (state.detail) state.detail = action.payload as Supplier; });
            builder.addCase(thunk.rejected, (state: SupplierState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };

        handleSingleAction(createSupplier);
        handleSingleAction(updateSupplier);
        handleSingleAction(bulkUpdateSuppliers);

        handleStatusAction(activateSupplier);
        handleStatusAction(deactivateSupplier);
        handleStatusAction(blockSupplier);
        handleStatusAction(unblockSupplier);
        handleStatusAction(archiveSupplier);
        handleStatusAction(restoreSupplier);
        handleStatusAction(changeSupplierStatus);
        handleStatusAction(setPreferredSupplier);
        handleStatusAction(unsetPreferredSupplier);
        handleStatusAction(addSupplierCapability);
        handleStatusAction(removeSupplierCapability);
        handleStatusAction(addSupplierTag);
        handleStatusAction(removeSupplierTag);
        handleStatusAction(setSupplierMetadata);
        handleStatusAction(linkSupplierCategories);
        handleStatusAction(unlinkSupplierCategories);

        builder.addCase(deleteSupplier.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(deleteSupplier.fulfilled, (state, action) => {
            state.loading = false;
            state.items = state.items.filter((item) => item.id !== action.payload);
            if (state.detail && state.detail.id === action.payload) state.detail = null;
        });
        builder.addCase(deleteSupplier.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(softDeleteSupplier.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(softDeleteSupplier.fulfilled, (state, action) => {
            state.loading = false;
            state.items = state.items.filter((item) => item.id !== action.payload);
            if (state.detail && state.detail.id === action.payload) state.detail = null;
        });
        builder.addCase(softDeleteSupplier.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });
    },
});

export const { setSupplierFilters, resetSupplierState } = supplierSlice.actions;
export default supplierSlice.reducer;