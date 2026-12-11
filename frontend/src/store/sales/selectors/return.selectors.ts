// frontend/src/store/sales/selectors/return.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { ReturnOrderListItem } from "@/types/sales";
import * as base from "./base.selectors";

export const selectReturnState = (state: RootState) => state.sales.returns.returns;
export const selectReturnDetailState = (state: RootState) => state.sales.returns.returnDetail;
export const selectReturnReasonsState = (state: RootState) => state.sales.returns.returnReasons;

export const selectReturns = (state: RootState) => base.selectItems(selectReturnState(state));
export const selectReturnMeta = (state: RootState) => base.selectMeta(selectReturnState(state));
export const selectReturnsLoading = (state: RootState) => base.selectLoading(selectReturnState(state));
export const selectReturnById = (state: RootState, id: string) => base.selectById(selectReturnState(state), id);

export const selectReturnDetail = (state: RootState) => base.selectEntity(selectReturnDetailState(state));
export const selectReturnDetailLoading = (state: RootState) => base.selectLoading(selectReturnDetailState(state));

export const selectReturnReasons = (state: RootState) => base.selectEntity(selectReturnReasonsState(state));

export const selectPendingReturns = createSelector([selectReturns], (items: ReturnOrderListItem[]) =>
    items.filter((r) => ["requested", "pending_approval"].includes(r.status)),
);

export const selectReturnsRequiringReceipt = createSelector([selectReturns], (items: ReturnOrderListItem[]) =>
    items.filter((r) => r.status === "approved"),
);