// frontend/src/store/catalog/slices/category.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { categoryService, type CatalogApiError } from "@/services/catalog";
import type { Category, CategoryCreatePayload, CategoryDetail, CategoryFilters, CategoryUpdatePayload } from "@/types/catalog";
import { createMutationState, createPaginatedState, type CatalogState } from "../types";

type CategorySliceState = CatalogState["categories"];

const initialState: CategorySliceState = {
    ...createPaginatedState<Category>(),
    ...createMutationState(),
    selected: null,
};

interface FetchListArgs {
    tenantSlug: string;
    filters?: CategoryFilters;
    signal?: AbortSignal;
}

interface FetchDetailArgs {
    tenantSlug: string;
    id: string;
    signal?: AbortSignal;
}

interface CreateArgs {
    tenantSlug: string;
    payload: CategoryCreatePayload;
}

interface UpdateArgs {
    tenantSlug: string;
    id: string;
    payload: CategoryUpdatePayload;
}

interface DeleteArgs {
    tenantSlug: string;
    id: string;
}

interface ActionArgs {
    tenantSlug: string;
    id: string;
}

export const fetchCategories = createAsyncThunk<{ items: Category[]; count: number; page: number; pageSize: number; totalPages: number; next: string | null; previous: string | null }, FetchListArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/fetchList",
    async ({ tenantSlug, filters, signal }, { rejectWithValue }) => {
        try {
            const result = await categoryService.list(tenantSlug, filters, { signal });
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

export const fetchCategoryDetail = createAsyncThunk<CategoryDetail, FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/fetchDetail",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await categoryService.getDetail(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const createCategory = createAsyncThunk<CategoryDetail, CreateArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/create",
    async ({ tenantSlug, payload }, { rejectWithValue }) => {
        try {
            return (await categoryService.create(tenantSlug, payload)) as CategoryDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const updateCategory = createAsyncThunk<CategoryDetail, UpdateArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/update",
    async ({ tenantSlug, id, payload }, { rejectWithValue }) => {
        try {
            return (await categoryService.patch(tenantSlug, id, payload)) as CategoryDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deleteCategory = createAsyncThunk<void, DeleteArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/delete",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            await categoryService.delete(tenantSlug, id);
            return;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const activateCategory = createAsyncThunk<CategoryDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/activate",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await categoryService.activate(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deactivateCategory = createAsyncThunk<CategoryDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/deactivate",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await categoryService.deactivate(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const archiveCategory = createAsyncThunk<CategoryDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/archive",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await categoryService.archive(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const restoreCategory = createAsyncThunk<CategoryDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/restore",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await categoryService.restore(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const fetchCategoryChildren = createAsyncThunk<Category[], FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/categories/fetchChildren",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await categoryService.listChildren(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

const upsertCategory = (state: CategorySliceState, category: Category) => {
    const index = state.items.findIndex((item) => item.id === category.id);
    if (index >= 0) {
        state.items[index] = category;
    } else {
        state.items.push(category);
    }
    if (state.selected && state.selected.id === category.id) {
        state.selected = category;
    }
};

const categorySlice = createSlice({
    name: "catalog/categories",
    initialState,
    reducers: {
        clearCategoryError(state) {
            state.error = null;
        },
        clearCategorySelected(state) {
            state.selected = null;
        },
        setCategorySelected(state, action: PayloadAction<Category | null>) {
            state.selected = action.payload;
        },
        resetCategories() {
            return { ...createPaginatedState<Category>(), ...createMutationState(), selected: null };
        },
    },
    extraReducers: (builder) => {
        builder.addCase(fetchCategories.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchCategories.fulfilled, (state, action) => {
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
        builder.addCase(fetchCategories.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(fetchCategoryDetail.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchCategoryDetail.fulfilled, (state, action) => {
            state.loading = false;
            state.selected = action.payload;
            upsertCategory(state, action.payload);
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchCategoryDetail.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(createCategory.pending, (state) => {
            state.creating = true;
            state.error = null;
        });
        builder.addCase(createCategory.fulfilled, (state, action) => {
            state.creating = false;
            upsertCategory(state, action.payload);
            state.count += 1;
        });
        builder.addCase(createCategory.rejected, (state, action) => {
            state.creating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(updateCategory.pending, (state) => {
            state.updating = true;
            state.error = null;
        });
        builder.addCase(updateCategory.fulfilled, (state, action) => {
            state.updating = false;
            upsertCategory(state, action.payload);
        });
        builder.addCase(updateCategory.rejected, (state, action) => {
            state.updating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(deleteCategory.pending, (state) => {
            state.deleting = true;
            state.error = null;
        });
        builder.addCase(deleteCategory.fulfilled, (state, action) => {
            state.deleting = false;
            state.items = state.items.filter((item) => item.id !== action.meta.arg.id);
            state.count = Math.max(0, state.count - 1);
            if (state.selected && state.selected.id === action.meta.arg.id) {
                state.selected = null;
            }
        });
        builder.addCase(deleteCategory.rejected, (state, action) => {
            state.deleting = false;
            state.error = action.payload ?? null;
        });

        const actionCases = [activateCategory, deactivateCategory, archiveCategory, restoreCategory] as const;
        for (const thunk of actionCases) {
            builder.addCase(thunk.pending, (state) => {
                state.actioning = true;
                state.error = null;
            });
            builder.addCase(thunk.fulfilled, (state, action) => {
                state.actioning = false;
                upsertCategory(state, action.payload);
            });
            builder.addCase(thunk.rejected, (state, action) => {
                state.actioning = false;
                state.error = action.payload ?? null;
            });
        }

        builder.addCase(fetchCategoryChildren.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchCategoryChildren.fulfilled, (state, action) => {
            state.loading = false;
            for (const child of action.payload) {
                upsertCategory(state, child);
            }
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchCategoryChildren.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });
    },
});

export const { clearCategoryError, clearCategorySelected, setCategorySelected, resetCategories } = categorySlice.actions;
export const categoryReducer = categorySlice.reducer;
export type { CategorySliceState };