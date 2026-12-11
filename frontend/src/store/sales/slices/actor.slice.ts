// frontend/src/store/sales/actor.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { salesPolicyService } from "@/services/sales";
import type { SalesActor, SalesPolicySnapshot } from "@/types/sales";
import type { SalesActorState } from "../types";
import { applyError, applyLoading } from "./shared";

const initialState: SalesActorState = {
    loading: false,
    error: null,
    lastUpdated: null,
    actor: null,
    policies: null,
    permissions: [],
    warehouseIds: [],
    isAdmin: false,
};

export const fetchSalesActor = createAsyncThunk<{ actor: SalesActor | null; policies: SalesPolicySnapshot | null }, { tenantSlug: string }>(
    "sales/actor/fetch",
    async ({ tenantSlug }) => {
        const policies = await salesPolicyService.snapshot(tenantSlug);
        return { actor: null, policies };
    },
);

export const salesActorSlice = createSlice({
    name: "salesActor",
    initialState,
    reducers: {
        setActor: (state, action: PayloadAction<SalesActor | null>) => {
            state.actor = action.payload;
            state.permissions = action.payload?.permission_codes ?? [];
            state.warehouseIds = action.payload?.warehouse_ids ?? [];
            state.isAdmin = Boolean(action.payload?.is_tenant_admin || action.payload?.is_platform_admin);
            state.lastUpdated = Date.now();
        },
        clearActor: (state) => {
            state.actor = null;
            state.policies = null;
            state.permissions = [];
            state.warehouseIds = [];
            state.isAdmin = false;
            state.lastUpdated = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchSalesActor.pending, (state) => applyLoading(state))
            .addCase(fetchSalesActor.fulfilled, (state, action) => {
                state.loading = false;
                state.error = null;
                state.lastUpdated = Date.now();
                state.policies = action.payload.policies;
            })
            .addCase(fetchSalesActor.rejected, (state, action) => applyError(state, action.error.message ?? "Failed to load sales actor"));
    },
});

export const { setActor, clearActor } = salesActorSlice.actions;
export default salesActorSlice.reducer;