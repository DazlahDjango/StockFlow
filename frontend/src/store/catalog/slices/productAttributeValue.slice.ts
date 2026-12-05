// frontend/src/store/catalog/slices/productAttributeValue.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { productAttributeValueService, type CatalogApiError } from "@/services/catalog";
import type { ProductAttributeValue, ProductAttributeValueCreatePayload, ProductAttributeValueDetail, ProductAttributeValueFilters, ProductAttributeValueUpdatePayload } from "@/types/catalog";
import { createMutationState, createPaginatedState, type CatalogState } from "../types";

type ProductAttributeValueSliceState = CatalogState["productAttributeValues"];

const initialState: ProductAttributeValueSliceState = {
    ...createPaginatedState<ProductAttributeValue>(),
    ...createMutationState(),
    selected: null,
};

interface FetchListArgs {
    tenantSlug: string;
    filters?: ProductAttributeValueFilters;
    signal?: AbortSignal;
}

interface FetchDetailArgs {
    tenantSlug: string;
    id: string;
    signal?: AbortSignal;
}

interface CreateArgs {
    tenantSlug: string;
    payload: ProductAttributeValueCreatePayload;
}

interface UpdateArgs {
    tenantSlug: string;
    id: string;
    payload: ProductAttributeValueUpdatePayload;
}

interface DeleteArgs {
    tenantSlug: string;
    id: string;
}

export const fetchProductAttributeValues = createAsyncThunk<{ items: ProductAttributeValue[]; count: number; page: number; pageSize: number; totalPages: number; next: string | null; previous: string | null }, FetchListArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributeValues/fetchList",
    async ({ tenantSlug, filters, signal }, { rejectWithValue }) => {
        try {
            const result = await productAttributeValueService.list(tenantSlug, filters, { signal });
            return {
                items: result.items,
                count: result.pagination.count ?? 0,
                page: result.pagination.page ?? 1,
                pageSize: result.pagination.page_size ?? 25,
                totalPages: result.pagination.num_pages ?? result.pagination.total_pages ?? 0,
                next: result.pagination.next ?? null,
                previous: result.pagination.previous ?? null,
            };
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const fetchProductAttributeValueDetail = createAsyncThunk<ProductAttributeValueDetail, FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributeValues/fetchDetail",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await productAttributeValueService.getDetail(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const createProductAttributeValue = createAsyncThunk<ProductAttributeValueDetail, CreateArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributeValues/create",
    async ({ tenantSlug, payload }, { rejectWithValue }) => {
        try {
            return await productAttributeValueService.create(tenantSlug, payload) as ProductAttributeValueDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const updateProductAttributeValue = createAsyncThunk<ProductAttributeValueDetail, UpdateArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributeValues/update",
    async ({ tenantSlug, id, payload }, { rejectWithValue }) => {
        try {
            return await productAttributeValueService.patch(tenantSlug, id, payload) as ProductAttributeValueDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deleteProductAttributeValue = createAsyncThunk<void, DeleteArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributeValues/delete",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            await productAttributeValueService.delete(tenantSlug, id);
            return;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

const upsertProductAttributeValue = (state: ProductAttributeValueSliceState, value: ProductAttributeValue) => {
    const index = state.items.findIndex((item) => item.id === value.id);
    if (index >= 0) {
        state.items[index] = value;
    } else {
        state.items.push(value);
    }
    if (state.selected && state.selected.id === value.id) {
        state.selected = value;
    }
};

const productAttributeValueSlice = createSlice({
    name: "catalog/productAttributeValues",
    initialState,
    reducers: {
        clearProductAttributeValueError(state) {
            state.error = null;
        },
        clearProductAttributeValueSelected(state) {
            state.selected = null;
        },
        setProductAttributeValueSelected(state, action: PayloadAction<ProductAttributeValue | null>) {
            state.selected = action.payload;
        },
        resetProductAttributeValues() {
            return { ...createPaginatedState<ProductAttributeValue>(), ...createMutationState(), selected: null };
        },
    },
    extraReducers: (builder) => {
        builder.addCase(fetchProductAttributeValues.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductAttributeValues.fulfilled, (state, action) => {
            state.loading = false;
            state.items = action.payload.items;
            state.count = action.payload.count;
            state.page = action.payload.page;
            state.pageSize = action.payload.pageSize;
            state.totalPages = action.payload.totalPages;
            state.next = action.payload.next;
            state.previous = action.payload.previous;
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchProductAttributeValues.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(fetchProductAttributeValueDetail.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductAttributeValueDetail.fulfilled, (state, action) => {
            state.loading = false;
            state.selected = action.payload;
            upsertProductAttributeValue(state, action.payload);
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchProductAttributeValueDetail.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(createProductAttributeValue.pending, (state) => {
            state.creating = true;
            state.error = null;
        });
        builder.addCase(createProductAttributeValue.fulfilled, (state, action) => {
            state.creating = false;
            upsertProductAttributeValue(state, action.payload);
            state.count += 1;
        });
        builder.addCase(createProductAttributeValue.rejected, (state, action) => {
            state.creating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(updateProductAttributeValue.pending, (state) => {
            state.updating = true;
            state.error = null;
        });
        builder.addCase(updateProductAttributeValue.fulfilled, (state, action) => {
            state.updating = false;
            upsertProductAttributeValue(state, action.payload);
        });
        builder.addCase(updateProductAttributeValue.rejected, (state, action) => {
            state.updating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(deleteProductAttributeValue.pending, (state) => {
            state.deleting = true;
            state.error = null;
        });
        builder.addCase(deleteProductAttributeValue.fulfilled, (state, action) => {
            state.deleting = false;
            state.items = state.items.filter((item) => item.id !== action.meta.arg.id);
            state.count = Math.max(0, state.count - 1);
            if (state.selected && state.selected.id === action.meta.arg.id) {
                state.selected = null;
            }
        });
        builder.addCase(deleteProductAttributeValue.rejected, (state, action) => {
            state.deleting = false;
            state.error = action.payload ?? null;
        });
    },
});

export const { clearProductAttributeValueError, clearProductAttributeValueSelected, setProductAttributeValueSelected, resetProductAttributeValues } = productAttributeValueSlice.actions;
export const productAttributeValueReducer = productAttributeValueSlice.reducer;
export type { ProductAttributeValueSliceState };