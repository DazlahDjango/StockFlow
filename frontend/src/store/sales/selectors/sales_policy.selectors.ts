// frontend/src/store/sales/selectors/sales_policy.selectors.ts

import type { RootState } from "@/store/types";
import * as base from "./base.selectors";

export const selectPolicyState = (state: RootState) => state.sales.policies.policies;
export const selectPolicyDetailState = (state: RootState) => state.sales.policies.policyDetail;
export const selectPolicySnapshotState = (state: RootState) => state.sales.policies.policySnapshot;

export const selectPolicies = (state: RootState) => base.selectItems(selectPolicyState(state));
export const selectPolicyMeta = (state: RootState) => base.selectMeta(selectPolicyState(state));
export const selectPoliciesLoading = (state: RootState) => base.selectLoading(selectPolicyState(state));
export const selectPolicyById = (state: RootState, id: string) => base.selectById(selectPolicyState(state), id);

export const selectPolicyDetail = (state: RootState) => base.selectEntity(selectPolicyDetailState(state));
export const selectPolicySnapshot = (state: RootState) => base.selectEntity(selectPolicySnapshotState(state));