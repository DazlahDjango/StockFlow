// frontend/src/store/catalog/slices/product.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { productService, type CatalogApiError } from "@/services/catalog";
import type { Product, ProductCreatePayload, ProductDetail, ProductFilters, ProductUpdatePayload, ProductVariant } from "@/types/catalog";
import { createMutationState, createPaginatedState, type CatalogState } from "../types";

type ProductSliceState = CatalogState["products"];

const initialState: ProductSliceState = {
    ...createPaginatedState<Product>(),
    ...createMutationState(),
    selected: null,
};

interface FetchListArgs {
    tenantSlug: string;
    filters?: ProductFilters;
    signal?: AbortSignal;
}

interface FetchDetailArgs {
    tenantSlug: string;
    id: string;
    signal?: AbortSignal;
}

interface CreateArgs {
    tenantSlug: string;
    payload: ProductCreatePayload;
}

interface UpdateArgs {
    tenantSlug: string;
    id: string;
    payload: ProductUpdatePayload;
}

interface DeleteArgs {
    tenantSlug: string;
    id: string;
}

interface ActionArgs {
    tenantSlug: string;
    id: string;
}

export const fetchProducts = createAsyncThunk<{ items: Product[]; count: number; page: number; pageSize: number; totalPages: number; next: string | null; previous: string | null }, FetchListArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/fetchList",
    async ({ tenantSlug, filters, signal }, { rejectWithValue }) => {
        try {
            const result = await productService.list(tenantSlug, filters, { signal });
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

export const fetchProductDetail = createAsyncThunk<ProductDetail, FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/fetchDetail",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await productService.getDetail(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const createProduct = createAsyncThunk<ProductDetail, CreateArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/create",
    async ({ tenantSlug, payload }, { rejectWithValue }) => {
        try {
            return await productService.create(tenantSlug, payload) as ProductDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const updateProduct = createAsyncThunk<ProductDetail, UpdateArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/update",
    async ({ tenantSlug, id, payload }, { rejectWithValue }) => {
        try {
            return await productService.patch(tenantSlug, id, payload) as ProductDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deleteProduct = createAsyncThunk<void, DeleteArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/delete",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            await productService.delete(tenantSlug, id);
            return;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const activateProduct = createAsyncThunk<ProductDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/activate",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productService.activate(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deactivateProduct = createAsyncThunk<ProductDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/deactivate",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productService.deactivate(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const publishProduct = createAsyncThunk<ProductDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/publish",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productService.publish(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const discontinueProduct = createAsyncThunk<ProductDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/discontinue",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productService.discontinue(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const archiveProduct = createAsyncThunk<ProductDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/archive",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productService.archive(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const archiveProductCascade = createAsyncThunk<ProductDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/archiveCascade",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productService.archiveCascade(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const restoreProduct = createAsyncThunk<ProductDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/restore",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await productService.restore(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const fetchProductVariantsOfProduct = createAsyncThunk<ProductVariant[], FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/products/fetchVariants",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await productService.listVariantsOfProduct(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

const upsertProduct = (state: ProductSliceState, product: Product) => {
    const index = state.items.findIndex((item) => item.id === product.id);
    if (index >= 0) {
        state.items[index] = product;
    } else {
        state.items.push(product);
    }
    if (state.selected && state.selected.id === product.id) {
        state.selected = product;
    }
};

const productSlice = createSlice({
    name: "catalog/products",
    initialState,
    reducers: {
        clearProductError(state) {
            state.error = null;
        },
        clearProductSelected(state) {
            state.selected = null;
        },
        setProductSelected(state, action: PayloadAction<Product | null>) {
            state.selected = action.payload;
        },
        resetProducts() {
            return { ...createPaginatedState<Product>(), ...createMutationState(), selected: null };
        },
    },
    extraReducers: (builder) => {
        builder.addCase(fetchProducts.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProducts.fulfilled, (state, action) => {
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
        builder.addCase(fetchProducts.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(fetchProductDetail.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductDetail.fulfilled, (state, action) => {
            state.loading = false;
            state.selected = action.payload;
            upsertProduct(state, action.payload);
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchProductDetail.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(createProduct.pending, (state) => {
            state.creating = true;
            state.error = null;
        });
        builder.addCase(createProduct.fulfilled, (state, action) => {
            state.creating = false;
            upsertProduct(state, action.payload);
            state.count += 1;
        });
        builder.addCase(createProduct.rejected, (state, action) => {
            state.creating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(updateProduct.pending, (state) => {
            state.updating = true;
            state.error = null;
        });
        builder.addCase(updateProduct.fulfilled, (state, action) => {
            state.updating = false;
            upsertProduct(state, action.payload);
        });
        builder.addCase(updateProduct.rejected, (state, action) => {
            state.updating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(deleteProduct.pending, (state) => {
            state.deleting = true;
            state.error = null;
        });
        builder.addCase(deleteProduct.fulfilled, (state, action) => {
            state.deleting = false;
            state.items = state.items.filter((item) => item.id !== action.meta.arg.id);
            state.count = Math.max(0, state.count - 1);
            if (state.selected && state.selected.id === action.meta.arg.id) {
                state.selected = null;
            }
        });
        builder.addCase(deleteProduct.rejected, (state, action) => {
            state.deleting = false;
            state.error = action.payload ?? null;
        });

        const actionCases = [activateProduct, deactivateProduct, publishProduct, discontinueProduct, archiveProduct, archiveProductCascade, restoreProduct] as const;
        for (const thunk of actionCases) {
            builder.addCase(thunk.pending, (state) => {
                state.actioning = true;
                state.error = null;
            });
            builder.addCase(thunk.fulfilled, (state, action) => {
                state.actioning = false;
                upsertProduct(state, action.payload);
            });
            builder.addCase(thunk.rejected, (state, action) => {
                state.actioning = false;
                state.error = action.payload ?? null;
            });
        }

        builder.addCase(fetchProductVariantsOfProduct.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchProductVariantsOfProduct.fulfilled, (state) => {
            state.loading = false;
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchProductVariantsOfProduct.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });
    },
});

export const { clearProductError, clearProductSelected, setProductSelected, resetProducts } = productSlice.actions;
export const productReducer = productSlice.reducer;
export type { ProductSliceState };