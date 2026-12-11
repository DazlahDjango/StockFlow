// frontend/src/store/sales/sales_policy.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { salesPolicyService } from "@/services/sales";
import type { SalesPolicy, SalesPolicyFilters, SalesPolicyListItem, SalesPolicySnapshot, SalesPolicyUpdatePayload } from "@/types/sales";
import type { SalesDetailState, SalesEntityState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchPolicies = createAsyncThunk<PaginatedPayload<SalesPolicyListItem>, { tenantSlug: string; filters?: SalesPolicyFilters }>(
    "sales/policies/fetchList",
    async ({ tenantSlug, filters }) => salesPolicyService.list(tenantSlug, filters ?? {}),
);

export const fetchPolicy = createAsyncThunk<SalesPolicy, { tenantSlug: string; policyId: string }>(
    "sales/policies/fetchDetail",
    async ({ tenantSlug, policyId }) => salesPolicyService.get(tenantSlug, policyId),
);

export const updatePolicy = createAsyncThunk<SalesPolicy, { tenantSlug: string; policyId: string; payload: SalesPolicyUpdatePayload }>(
    "sales/policies/update",
    async ({ tenantSlug, policyId, payload }) => salesPolicyService.update(tenantSlug, policyId, payload),
);

export const fetchPolicySnapshot = createAsyncThunk<SalesPolicySnapshot, { tenantSlug: string }>(
    "sales/policies/fetchSnapshot",
    async ({ tenantSlug }) => salesPolicyService.snapshot(tenantSlug),
);

interface PolicySliceState {
    policies: SalesEntityState<SalesPolicy, SalesPolicyListItem>;
    policyDetail: SalesDetailState<SalesPolicy>;
    policySnapshot: SalesDetailState<SalesPolicySnapshot>;
}

const initialState: PolicySliceState = {
    policies: emptyEntityState<SalesPolicy, SalesPolicyListItem>(),
    policyDetail: emptyDetailState<SalesPolicy>(),
    policySnapshot: emptyDetailState<SalesPolicySnapshot>(),
};

export const salesPolicySlice = createSlice({
    name: "salesPolicies",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchPolicies.pending, (state) => applyLoading(state.policies))
            .addCase(fetchPolicies.fulfilled, (state, action) => applyPaginated<SalesPolicy, SalesPolicyListItem>(state.policies, action))
            .addCase(fetchPolicies.rejected, (state, action) => applyError(state.policies, action.error.message ?? "Failed to fetch policies"))

            .addCase(fetchPolicy.pending, (state) => applyLoading(state.policyDetail))
            .addCase(fetchPolicy.fulfilled, (state, action) => applyDetail(state.policyDetail, action))
            .addCase(fetchPolicy.rejected, (state, action) => applyError(state.policyDetail, action.error.message ?? "Failed to fetch policy"))

            .addCase(updatePolicy.fulfilled, (state, action) => {
                state.policyDetail.data = action.payload;
                state.policyDetail.lastUpdated = Date.now();
            })

            .addCase(fetchPolicySnapshot.pending, (state) => applyLoading(state.policySnapshot))
            .addCase(fetchPolicySnapshot.fulfilled, (state, action) => applyDetail(state.policySnapshot, action))
            .addCase(fetchPolicySnapshot.rejected, (state, action) => applyError(state.policySnapshot, action.error.message ?? "Failed to fetch policy snapshot"));
    },
});

export default salesPolicySlice.reducer;