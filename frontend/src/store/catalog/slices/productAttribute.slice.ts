// frontend/src/store/catalog/slices/productAttribute.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { productAttributeService, type CatalogApiError } from "@/services/catalog";
import type { ProductAttribute, ProductAttributeCreatePayload, ProductAttributeDetail, ProductAttributeFilters, ProductAttributeUpdatePayload, ProductAttributeValue } from "@/types/catalog";
import { createMutationState, createPaginatedState, type CatalogState } from "../types";

type ProductAttributeSliceState = CatalogState["productAttributes"];

const initialState: ProductAttributeSliceState = {
    ...createPaginatedState<ProductAttribute>(),
    ...createMutationState(),
    selected: null,
};

interface FetchListArgs {
    tenantSlug: string;
    filters?: ProductAttributeFilters;
    signal?: AbortSignal;
}

interface FetchDetailArgs {
    tenantSlug: string;
    id: string;
    signal?: AbortSignal;
}

interface CreateArgs {
    tenantSlug: string;
    payload: ProductAttributeCreatePayload;
}

interface UpdateArgs {
    tenantSlug: string;
    id: string;
    payload: ProductAttributeUpdatePayload;
}

interface DeleteArgs {
    tenantSlug: string;
    id: string;
}

interface ActionArgs {
    tenantSlug: string;
    id: string;
}

export const fetchProductAttributes = createAsyncThunk<{ items: ProductAttribute[]; count: number; page: number; pageSize: number; totalPages: number; next: string | null; previous: string | null }, FetchListArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributes/fetchList",
    async ({ tenantSlug, filters, signal }, { rejectWithValue }) => {
        try {
            const result = await productAttributeService.list(tenantSlug, filters, { signal });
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

export const fetchProductAttributeDetail = createAsyncThunk<ProductAttributeDetail, FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributes/fetchDetail",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await productAttributeService.getDetail(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const createProductAttribute = createAsyncThunk<ProductAttributeDetail, CreateArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributes/create",
    async ({ tenantSlug, payload }, { rejectWithValue }) => {
        try {
            return await productAttributeService.create(tenantSlug, payload) as ProductAttributeDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const updateProductAttribute = createAsyncThunk<ProductAttributeDetail, UpdateArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributes/update",
    async ({ tenantSlug, id, payload }, { rejectWithValue }) => {
        try {
            return await productAttributeService.patch(tenantSlug, id, payload) as ProductAttributeDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deleteProductAttribute = createAsyncThunk<void, DeleteArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributes/delete",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            await productAttributeService.delete(tenantSlug, id);
            return;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const activateProductAttribute = createAsyncThunk<ProductAttributeDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributes/activate",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productAttributeService.activate(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const restoreProductAttribute = createAsyncThunk<ProductAttributeDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributes/restore",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productAttributeService.restore(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const fetchProductAttributeValuesOfAttribute = createAsyncThunk<ProductAttributeValue[], FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/productAttributes/fetchValues",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await productAttributeService.listValuesOfAttribute(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

const upsertProductAttribute = (state: ProductAttributeSliceState, attribute: ProductAttribute) => {
    const index = state.items.findIndex((item) => item.id === attribute.id);
    if (index >= 0) {
        state.items[index] = attribute;
    } else {
        state.items.push(attribute);
    }
    if (state.selected && state.selected.id === attribute.id) {
        state.selected = attribute;
    }
};

const productAttributeSlice = createSlice({
    name: "catalog/productAttributes",
    initialState,
    reducers: {
        clearProductAttributeError(state) {
            state.error = null;
        },
        clearProductAttributeSelected(state) {
            state.selected = null;
        },
        setProductAttributeSelected(state, action: PayloadAction<ProductAttribute | null>) {
            state.selected = action.payload;
        },
        resetProductAttributes() {
            return { ...createPaginatedState<ProductAttribute>(), ...createMutationState(), selected: null };
        },
    },
    extraReducers: (builder) => {
        builder.addCase(fetchProductAttributes.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductAttributes.fulfilled, (state, action) => {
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
        builder.addCase(fetchProductAttributes.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(fetchProductAttributeDetail.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductAttributeDetail.fulfilled, (state, action) => {
            state.loading = false;
            state.selected = action.payload;
            upsertProductAttribute(state, action.payload);
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchProductAttributeDetail.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(createProductAttribute.pending, (state) => {
            state.creating = true;
            state.error = null;
        });
        builder.addCase(createProductAttribute.fulfilled, (state, action) => {
            state.creating = false;
            upsertProductAttribute(state, action.payload);
            state.count += 1;
        });
        builder.addCase(createProductAttribute.rejected, (state, action) => {
            state.creating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(updateProductAttribute.pending, (state) => {
            state.updating = true;
            state.error = null;
        });
        builder.addCase(updateProductAttribute.fulfilled, (state, action) => {
            state.updating = false;
            upsertProductAttribute(state, action.payload);
        });
        builder.addCase(updateProductAttribute.rejected, (state, action) => {
            state.updating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(deleteProductAttribute.pending, (state) => {
            state.deleting = true;
            state.error = null;
        });
        builder.addCase(deleteProductAttribute.fulfilled, (state, action) => {
            state.deleting = false;
            state.items = state.items.filter((item) => item.id !== action.meta.arg.id);
            state.count = Math.max(0, state.count - 1);
            if (state.selected && state.selected.id === action.meta.arg.id) {
                state.selected = null;
            }
        });
        builder.addCase(deleteProductAttribute.rejected, (state, action) => {
            state.deleting = false;
            state.error = action.payload ?? null;
        });

        const actionCases = [activateProductAttribute, restoreProductAttribute] as const;
        for (const thunk of actionCases) {
            builder.addCase(thunk.pending, (state) => {
                state.actioning = true;
                state.error = null;
            });
            builder.addCase(thunk.fulfilled, (state, action) => {
                state.actioning = false;
                upsertProductAttribute(state, action.payload);
            });
            builder.addCase(thunk.rejected, (state, action) => {
                state.actioning = false;
                state.error = action.payload ?? null;
            });
        }

        builder.addCase(fetchProductAttributeValuesOfAttribute.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductAttributeValuesOfAttribute.fulfilled, (state) => {
            state.loading = false;
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchProductAttributeValuesOfAttribute.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });
    },
});

export const { clearProductAttributeError, clearProductAttributeSelected, setProductAttributeSelected, resetProductAttributes } = productAttributeSlice.actions;
export const productAttributeReducer = productAttributeSlice.reducer;
export type { ProductAttributeSliceState };