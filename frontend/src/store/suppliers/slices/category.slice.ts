// frontend/src/store/suppliers/slices/category.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { categoryService } from "@/services/suppliers";
import type { SupplierCategory, SupplierCategoryCreatePayload, SupplierCategoryUpdatePayload, SupplierCategoryMovePayload } from "@/types/suppliers";
import type { CategoryState } from "../types";

const initialState: CategoryState = { items: [], tree: [], detail: null, loading: false, error: null, lastUpdated: null };

export const fetchCategories = createAsyncThunk("suppliers/categories/fetchList", async ({ tenantSlug, signal }: { tenantSlug: string; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await categoryService.list(tenantSlug, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchCategoryTree = createAsyncThunk("suppliers/categories/fetchTree", async ({ tenantSlug, signal }: { tenantSlug: string; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await categoryService.getTree(tenantSlug, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchCategoryDetail = createAsyncThunk("suppliers/categories/fetchDetail", async ({ tenantSlug, id, signal }: { tenantSlug: string; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await categoryService.get(tenantSlug, id, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const createCategory = createAsyncThunk("suppliers/categories/create", async ({ tenantSlug, payload }: { tenantSlug: string; payload: SupplierCategoryCreatePayload }, { rejectWithValue }) => {
    try { return await categoryService.create(tenantSlug, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const updateCategory = createAsyncThunk("suppliers/categories/update", async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierCategoryUpdatePayload }, { rejectWithValue }) => {
    try { return await categoryService.update(tenantSlug, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const deleteCategory = createAsyncThunk("suppliers/categories/delete", async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
    try { await categoryService.delete(tenantSlug, id); return id; } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const restoreCategory = createAsyncThunk("suppliers/categories/restore", async ({ tenantSlug, id }: { tenantSlug: string; id: number }, { rejectWithValue }) => {
    try { return await categoryService.restore(tenantSlug, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const moveCategory = createAsyncThunk("suppliers/categories/move", async ({ tenantSlug, id, payload }: { tenantSlug: string; id: number; payload: SupplierCategoryMovePayload }, { rejectWithValue }) => {
    try { return await categoryService.move(tenantSlug, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const categorySlice = createSlice({
    name: "suppliers/categories",
    initialState,
    reducers: { resetCategoryState: () => initialState },
    extraReducers: (builder) => {
        const handleDetail = (thunk: any) => {
            builder.addCase(thunk.pending, (state: CategoryState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: CategoryState, action: any) => { state.loading = false; state.detail = action.payload as SupplierCategory; });
            builder.addCase(thunk.rejected, (state: CategoryState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };

        builder.addCase(fetchCategories.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchCategories.fulfilled, (state, action) => { state.loading = false; state.items = action.payload as never; state.lastUpdated = Date.now(); });
        builder.addCase(fetchCategories.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(fetchCategoryTree.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchCategoryTree.fulfilled, (state, action) => { state.loading = false; state.tree = action.payload as never; state.lastUpdated = Date.now(); });
        builder.addCase(fetchCategoryTree.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        handleDetail(fetchCategoryDetail);
        handleDetail(createCategory);
        handleDetail(updateCategory);
        handleDetail(restoreCategory);
        handleDetail(moveCategory);

        builder.addCase(deleteCategory.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(deleteCategory.fulfilled, (state, action) => {
            state.loading = false;
            state.items = state.items.filter((item) => item.id !== action.payload);
            if (state.detail && state.detail.id === action.payload) state.detail = null;
        });
        builder.addCase(deleteCategory.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });
    },
});
export const { resetCategoryState } = categorySlice.actions;
export default categorySlice.reducer;