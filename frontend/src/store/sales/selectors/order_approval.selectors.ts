// frontend/src/store/sales/selectors/order_approval.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import * as base from "./base.selectors";

export const selectOrderApprovalState = (state: RootState) => state.sales.orderApprovals;

export const selectPendingApprovals = (state: RootState) => state.sales.orderApprovals.items;
export const selectPendingApprovalsLoading = (state: RootState) => base.selectLoading(selectOrderApprovalState(state));
export const selectPendingApprovalsError = (state: RootState) => base.selectError(selectOrderApprovalState(state));

export const selectPendingApprovalsCount = createSelector([selectPendingApprovals], (orders) => orders.length);