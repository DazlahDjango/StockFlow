// frontend/src/store/suppliers/slices/quota.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { quotaService } from "@/services/suppliers";
import type { SupplierQuota, SupplierQuotaDetailResponse, SupplierQuotaKey, SupplierQuotaSnapshotEntry } from "@/types/suppliers";
import type { QuotaState } from "../types";

const initialState: QuotaState = { items: [], snapshot: [], detail: null, loading: false, error: null, lastUpdated: null };

export const fetchQuotas = createAsyncThunk("suppliers/quotas/fetchList", async ({ tenantSlug, signal }: { tenantSlug: string; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await quotaService.list(tenantSlug, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchQuotaSnapshot = createAsyncThunk("suppliers/quotas/fetchSnapshot", async ({ tenantSlug, signal }: { tenantSlug: string; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await quotaService.getSnapshot(tenantSlug, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchQuotaDetail = createAsyncThunk("suppliers/quotas/fetchDetail", async ({ tenantSlug, key, signal }: { tenantSlug: string; key: SupplierQuotaKey; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await quotaService.get(tenantSlug, key, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const setQuotaLimit = createAsyncThunk("suppliers/quotas/setLimit", async ({ tenantSlug, key, limit }: { tenantSlug: string; key: SupplierQuotaKey; limit: number }, { rejectWithValue }) => {
    try { return await quotaService.setLimit(tenantSlug, key, limit); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const setQuotaUsage = createAsyncThunk("suppliers/quotas/setUsage", async ({ tenantSlug, key, used }: { tenantSlug: string; key: SupplierQuotaKey; used: number }, { rejectWithValue }) => {
    try { return await quotaService.setUsage(tenantSlug, key, used); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const incrementQuota = createAsyncThunk("suppliers/quotas/increment", async ({ tenantSlug, key, amount }: { tenantSlug: string; key: SupplierQuotaKey; amount: number }, { rejectWithValue }) => {
    try { return await quotaService.increment(tenantSlug, key, amount); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const decrementQuota = createAsyncThunk("suppliers/quotas/decrement", async ({ tenantSlug, key, amount }: { tenantSlug: string; key: SupplierQuotaKey; amount: number }, { rejectWithValue }) => {
    try { return await quotaService.decrement(tenantSlug, key, amount); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const resetQuota = createAsyncThunk("suppliers/quotas/reset", async ({ tenantSlug, key }: { tenantSlug: string; key: SupplierQuotaKey }, { rejectWithValue }) => {
    try { return await quotaService.reset(tenantSlug, key); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const ensureDefaultQuotas = createAsyncThunk("suppliers/quotas/ensureDefaults", async ({ tenantSlug }: { tenantSlug: string }, { rejectWithValue }) => {
    try { return await quotaService.ensureDefaults(tenantSlug); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const quotaSlice = createSlice({
    name: "suppliers/quotas",
    initialState,
    reducers: { resetQuotaState: () => initialState },
    extraReducers: (builder) => {
        builder.addCase(fetchQuotas.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchQuotas.fulfilled, (state, action) => { state.loading = false; state.items = action.payload as never; state.lastUpdated = Date.now(); });
        builder.addCase(fetchQuotas.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(fetchQuotaSnapshot.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchQuotaSnapshot.fulfilled, (state, action) => { state.loading = false; state.snapshot = action.payload as SupplierQuotaSnapshotEntry[]; });
        builder.addCase(fetchQuotaSnapshot.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        builder.addCase(fetchQuotaDetail.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchQuotaDetail.fulfilled, (state, action) => { state.loading = false; state.detail = action.payload as SupplierQuotaDetailResponse; });
        builder.addCase(fetchQuotaDetail.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });

        const handleQuotaAction = (thunk: any) => {
            builder.addCase(thunk.pending, (state: QuotaState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: QuotaState, action: any) => {
                state.loading = false;
                const index = state.items.findIndex((item) => item.key === (action.payload as SupplierQuota).key);
                if (index >= 0) state.items[index] = action.payload as never;
            });
            builder.addCase(thunk.rejected, (state: QuotaState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };

        handleQuotaAction(setQuotaLimit);
        handleQuotaAction(setQuotaUsage);
        handleQuotaAction(incrementQuota);
        handleQuotaAction(decrementQuota);
        handleQuotaAction(resetQuota);

        builder.addCase(ensureDefaultQuotas.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(ensureDefaultQuotas.fulfilled, (state, action) => { state.loading = false; state.items = action.payload as never; });
        builder.addCase(ensureDefaultQuotas.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });
    },
});
export const { resetQuotaState } = quotaSlice.actions;
export default quotaSlice.reducer;