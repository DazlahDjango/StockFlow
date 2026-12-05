// frontend/src/store/catalog/slices/productVariant.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { productVariantService, type CatalogApiError } from "@/services/catalog";
import type { ProductVariant, ProductVariantCreatePayload, ProductVariantDetail, ProductVariantFilters, ProductVariantUpdatePayload } from "@/types/catalog";
import { createMutationState, createPaginatedState, type CatalogState } from "../types";

type ProductVariantSliceState = CatalogState["productVariants"];

const initialState: ProductVariantSliceState = {
    ...createPaginatedState<ProductVariant>(),
    ...createMutationState(),
    selected: null,
};

interface FetchListArgs {
    tenantSlug: string;
    filters?: ProductVariantFilters;
    signal?: AbortSignal;
}

interface FetchDetailArgs {
    tenantSlug: string;
    id: string;
    signal?: AbortSignal;
}

interface CreateArgs {
    tenantSlug: string;
    payload: ProductVariantCreatePayload;
}

interface UpdateArgs {
    tenantSlug: string;
    id: string;
    payload: ProductVariantUpdatePayload;
}

interface DeleteArgs {
    tenantSlug: string;
    id: string;
}

interface ActionArgs {
    tenantSlug: string;
    id: string;
}

export const fetchProductVariants = createAsyncThunk<{ items: ProductVariant[]; count: number; page: number; pageSize: number; totalPages: number; next: string | null; previous: string | null }, FetchListArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/fetchList",
    async ({ tenantSlug, filters, signal }, { rejectWithValue }) => {
        try {
            const result = await productVariantService.list(tenantSlug, filters, { signal });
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

export const fetchProductVariantDetail = createAsyncThunk<ProductVariantDetail, FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/fetchDetail",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await productVariantService.getDetail(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const createProductVariant = createAsyncThunk<ProductVariantDetail, CreateArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/create",
    async ({ tenantSlug, payload }, { rejectWithValue }) => {
        try {
            return await productVariantService.create(tenantSlug, payload) as ProductVariantDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const updateProductVariant = createAsyncThunk<ProductVariantDetail, UpdateArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/update",
    async ({ tenantSlug, id, payload }, { rejectWithValue }) => {
        try {
            return await productVariantService.patch(tenantSlug, id, payload) as ProductVariantDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deleteProductVariant = createAsyncThunk<void, DeleteArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/delete",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            await productVariantService.delete(tenantSlug, id);
            return;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const activateProductVariant = createAsyncThunk<ProductVariantDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/activate",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productVariantService.activate(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deactivateProductVariant = createAsyncThunk<ProductVariantDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/deactivate",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productVariantService.deactivate(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const archiveProductVariant = createAsyncThunk<ProductVariantDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/archive",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productVariantService.archive(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const restoreProductVariant = createAsyncThunk<ProductVariantDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/productVariants/restore",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productVariantService.restore(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

const upsertProductVariant = (state: ProductVariantSliceState, variant: ProductVariant) => {
    const index = state.items.findIndex((item) => item.id === variant.id);
    if (index >= 0) {
        state.items[index] = variant;
    } else {
        state.items.push(variant);
    }
    if (state.selected && state.selected.id === variant.id) {
        state.selected = variant;
    }
};

const productVariantSlice = createSlice({
    name: "catalog/productVariants",
    initialState,
    reducers: {
        clearProductVariantError(state) {
            state.error = null;
        },
        clearProductVariantSelected(state) {
            state.selected = null;
        },
        setProductVariantSelected(state, action: PayloadAction<ProductVariant | null>) {
            state.selected = action.payload;
        },
        resetProductVariants() {
            return { ...createPaginatedState<ProductVariant>(), ...createMutationState(), selected: null };
        },
    },
    extraReducers: (builder) => {
        builder.addCase(fetchProductVariants.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductVariants.fulfilled, (state, action) => {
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
        builder.addCase(fetchProductVariants.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(fetchProductVariantDetail.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductVariantDetail.fulfilled, (state, action) => {
            state.loading = false;
            state.selected = action.payload;
            upsertProductVariant(state, action.payload);
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchProductVariantDetail.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(createProductVariant.pending, (state) => {
            state.creating = true;
            state.error = null;
        });
        builder.addCase(createProductVariant.fulfilled, (state, action) => {
            state.creating = false;
            upsertProductVariant(state, action.payload);
            state.count += 1;
        });
        builder.addCase(createProductVariant.rejected, (state, action) => {
            state.creating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(updateProductVariant.pending, (state) => {
            state.updating = true;
            state.error = null;
        });
        builder.addCase(updateProductVariant.fulfilled, (state, action) => {
            state.updating = false;
            upsertProductVariant(state, action.payload);
        });
        builder.addCase(updateProductVariant.rejected, (state, action) => {
            state.updating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(deleteProductVariant.pending, (state) => {
            state.deleting = true;
            state.error = null;
        });
        builder.addCase(deleteProductVariant.fulfilled, (state, action) => {
            state.deleting = false;
            state.items = state.items.filter((item) => item.id !== action.meta.arg.id);
            state.count = Math.max(0, state.count - 1);
            if (state.selected && state.selected.id === action.meta.arg.id) {
                state.selected = null;
            }
        });
        builder.addCase(deleteProductVariant.rejected, (state, action) => {
            state.deleting = false;
            state.error = action.payload ?? null;
        });

        const actionCases = [activateProductVariant, deactivateProductVariant, archiveProductVariant, restoreProductVariant] as const;
        for (const thunk of actionCases) {
            builder.addCase(thunk.pending, (state) => {
                state.actioning = true;
                state.error = null;
            });
            builder.addCase(thunk.fulfilled, (state, action) => {
                state.actioning = false;
                upsertProductVariant(state, action.payload);
            });
            builder.addCase(thunk.rejected, (state, action) => {
                state.actioning = false;
                state.error = action.payload ?? null;
            });
        }
    },
});

export const { clearProductVariantError, clearProductVariantSelected, setProductVariantSelected, resetProductVariants } = productVariantSlice.actions;
export const productVariantReducer = productVariantSlice.reducer;
export type { ProductVariantSliceState };