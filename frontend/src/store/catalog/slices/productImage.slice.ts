// frontend/src/store/catalog/slices/productImage.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { productImageService, type CatalogApiError } from "@/services/catalog";
import type { ProductImage, ProductImageCreatePayload, ProductImageDetail, ProductImageFilters, ProductImageUpdatePayload } from "@/types/catalog";
import { createMutationState, createPaginatedState, type CatalogState } from "../types";

type ProductImageSliceState = CatalogState["productImages"];

const initialState: ProductImageSliceState = {
    ...createPaginatedState<ProductImage>(),
    ...createMutationState(),
    selected: null,
};

interface FetchListArgs {
    tenantSlug: string;
    filters?: ProductImageFilters;
    signal?: AbortSignal;
}

interface FetchDetailArgs {
    tenantSlug: string;
    id: string;
    signal?: AbortSignal;
}

interface CreateArgs {
    tenantSlug: string;
    payload: ProductImageCreatePayload;
}

interface UpdateArgs {
    tenantSlug: string;
    id: string;
    payload: ProductImageUpdatePayload;
}

interface DeleteArgs {
    tenantSlug: string;
    id: string;
}

interface ActionArgs {
    tenantSlug: string;
    id: string;
}

export const fetchProductImages = createAsyncThunk<{ items: ProductImage[]; count: number; page: number; pageSize: number; totalPages: number; next: string | null; previous: string | null }, FetchListArgs, { rejectValue: CatalogApiError }>(
    "catalog/productImages/fetchList",
    async ({ tenantSlug, filters, signal }, { rejectWithValue }) => {
        try {
            const result = await productImageService.list(tenantSlug, filters, { signal });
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

export const fetchProductImageDetail = createAsyncThunk<ProductImageDetail, FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/productImages/fetchDetail",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await productImageService.getDetail(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const createProductImage = createAsyncThunk<ProductImageDetail, CreateArgs, { rejectValue: CatalogApiError }>(
    "catalog/productImages/create",
    async ({ tenantSlug, payload }, { rejectWithValue }) => {
        try {
            return await productImageService.create(tenantSlug, payload) as ProductImageDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const updateProductImage = createAsyncThunk<ProductImageDetail, UpdateArgs, { rejectValue: CatalogApiError }>(
    "catalog/productImages/update",
    async ({ tenantSlug, id, payload }, { rejectWithValue }) => {
        try {
            return await productImageService.patch(tenantSlug, id, payload) as ProductImageDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deleteProductImage = createAsyncThunk<void, DeleteArgs, { rejectValue: CatalogApiError }>(
    "catalog/productImages/delete",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            await productImageService.delete(tenantSlug, id);
            return;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const setPrimaryProductImage = createAsyncThunk<ProductImageDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/productImages/setPrimary",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productImageService.setPrimary(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

const upsertProductImage = (state: ProductImageSliceState, image: ProductImage) => {
    const index = state.items.findIndex((item) => item.id === image.id);
    if (index >= 0) {
        state.items[index] = image;
    } else {
        state.items.push(image);
    }
    if (state.selected && state.selected.id === image.id) {
        state.selected = image;
    }
};

const productImageSlice = createSlice({
    name: "catalog/productImages",
    initialState,
    reducers: {
        clearProductImageError(state) {
            state.error = null;
        },
        clearProductImageSelected(state) {
            state.selected = null;
        },
        setProductImageSelected(state, action: PayloadAction<ProductImage | null>) {
            state.selected = action.payload;
        },
        resetProductImages() {
            return { ...createPaginatedState<ProductImage>(), ...createMutationState(), selected: null };
        },
    },
    extraReducers: (builder) => {
        builder.addCase(fetchProductImages.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductImages.fulfilled, (state, action) => {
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
        builder.addCase(fetchProductImages.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(fetchProductImageDetail.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductImageDetail.fulfilled, (state, action) => {
            state.loading = false;
            state.selected = action.payload;
            upsertProductImage(state, action.payload);
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchProductImageDetail.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(createProductImage.pending, (state) => {
            state.creating = true;
            state.error = null;
        });
        builder.addCase(createProductImage.fulfilled, (state, action) => {
            state.creating = false;
            upsertProductImage(state, action.payload);
            state.count += 1;
        });
        builder.addCase(createProductImage.rejected, (state, action) => {
            state.creating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(updateProductImage.pending, (state) => {
            state.updating = true;
            state.error = null;
        });
        builder.addCase(updateProductImage.fulfilled, (state, action) => {
            state.updating = false;
            upsertProductImage(state, action.payload);
        });
        builder.addCase(updateProductImage.rejected, (state, action) => {
            state.updating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(deleteProductImage.pending, (state) => {
            state.deleting = true;
            state.error = null;
        });
        builder.addCase(deleteProductImage.fulfilled, (state, action) => {
            state.deleting = false;
            state.items = state.items.filter((item) => item.id !== action.meta.arg.id);
            state.count = Math.max(0, state.count - 1);
            if (state.selected && state.selected.id === action.meta.arg.id) {
                state.selected = null;
            }
        });
        builder.addCase(deleteProductImage.rejected, (state, action) => {
            state.deleting = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(setPrimaryProductImage.pending, (state) => {
            state.actioning = true;
            state.error = null;
        });
        builder.addCase(setPrimaryProductImage.fulfilled, (state, action) => {
            state.actioning = false;
            const target = action.payload;
            state.items = state.items.map((item) => (item.product === target.product ? { ...item, is_primary: item.id === target.id } : item));
            if (state.selected && state.selected.product === target.product) {
                state.selected = { ...state.selected, is_primary: state.selected.id === target.id };
            }
        });
        builder.addCase(setPrimaryProductImage.rejected, (state, action) => {
            state.actioning = false;
            state.error = action.payload ?? null;
        });
    },
});

export const { clearProductImageError, clearProductImageSelected, setProductImageSelected, resetProductImages } = productImageSlice.actions;
export const productImageReducer = productImageSlice.reducer;
export type { ProductImageSliceState };