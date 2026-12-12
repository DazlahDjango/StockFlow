// frontend/src/store/suppliers/slices/lookup.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { lookupService, supplierService } from "@/services/suppliers";
import type { SupplierLookupItem, SupplierSummary } from "@/types/suppliers";
import type { LookupState } from "../types";

const initialState: LookupState = { items: [], searchResults: [], cachedSummaries: {}, loading: false, error: null, lastUpdated: null };

export const fetchLookup = createAsyncThunk("suppliers/lookup/fetch", async ({ tenantSlug, term, limit, signal }: { tenantSlug: string; term?: string; limit?: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await lookupService.lookup(tenantSlug, term, limit, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const searchSuppliersLookup = createAsyncThunk("suppliers/lookup/search", async ({ tenantSlug, term, limit, signal }: { tenantSlug: string; term: string; limit?: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await lookupService.search(tenantSlug, term, limit, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchLookupSupplierSummary = createAsyncThunk("suppliers/lookup/fetchSummary", async ({ tenantSlug, id, signal }: { tenantSlug: string; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await supplierService.getSummary(tenantSlug, id, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const lookupSlice = createSlice({
    name: "suppliers/lookup",
    initialState,
    reducers: { resetLookupState: () => initialState },
    extraReducers: (builder) => {
        builder.addCase(fetchLookup.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchLookup.fulfilled, (state, action) => { state.loading = false; state.items = action.payload as SupplierLookupItem[]; state.lastUpdated = Date.now(); });
        builder.addCase(fetchLookup.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(searchSuppliersLookup.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(searchSuppliersLookup.fulfilled, (state, action) => { state.loading = false; state.searchResults = action.payload as SupplierLookupItem[]; });
        builder.addCase(searchSuppliersLookup.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(fetchLookupSupplierSummary.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchLookupSupplierSummary.fulfilled, (state, action) => {
            state.loading = false;
            state.cachedSummaries[(action.payload as SupplierSummary).id] = action.payload as SupplierSummary;
        });
        builder.addCase(fetchLookupSupplierSummary.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });
    },
});
export const { resetLookupState } = lookupSlice.actions;
export default lookupSlice.reducer;