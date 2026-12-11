// frontend/src/store/sales/selectors/order_cancellation.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { CancellationListItem } from "@/types/sales";
import * as base from "./base.selectors";

export const selectCancellationState = (state: RootState) => state.sales.cancellations.cancellations;
export const selectCancellationDetailState = (state: RootState) => state.sales.cancellations.cancellationDetail;
export const selectCancellationOrderState = (state: RootState) => state.sales.cancellations.cancellationOrder;

export const selectCancellations = (state: RootState) => base.selectItems(selectCancellationState(state));
export const selectCancellationMeta = (state: RootState) => base.selectMeta(selectCancellationState(state));
export const selectCancellationsLoading = (state: RootState) => base.selectLoading(selectCancellationState(state));
export const selectCancellationById = (state: RootState, id: string) => base.selectById(selectCancellationState(state), id);

export const selectCancellationDetail = (state: RootState) => base.selectEntity(selectCancellationDetailState(state));
export const selectCancellationOrder = (state: RootState) => base.selectEntity(selectCancellationOrderState(state));

export const selectPendingCancellations = createSelector([selectCancellations], (items: CancellationListItem[]) =>
    items.filter((c) => c.status === "requested"),
);