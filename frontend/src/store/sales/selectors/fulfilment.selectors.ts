// frontend/src/store/sales/selectors/fulfilment.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { FulfilmentListItem } from "@/types/sales";
import * as base from "./base.selectors";

export const selectFulfilmentState = (state: RootState) => state.sales.fulfilments.fulfilments;
export const selectFulfilmentDetailState = (state: RootState) => state.sales.fulfilments.fulfilmentDetail;

export const selectFulfilments = (state: RootState) => base.selectItems(selectFulfilmentState(state));
export const selectFulfilmentMeta = (state: RootState) => base.selectMeta(selectFulfilmentState(state));
export const selectFulfilmentsLoading = (state: RootState) => base.selectLoading(selectFulfilmentState(state));
export const selectFulfilmentById = (state: RootState, id: string) => base.selectById(selectFulfilmentState(state), id);

export const selectFulfilmentDetail = (state: RootState) => base.selectEntity(selectFulfilmentDetailState(state));
export const selectFulfilmentDetailLoading = (state: RootState) => base.selectLoading(selectFulfilmentDetailState(state));

export const selectPendingFulfilments = createSelector([selectFulfilments], (items: FulfilmentListItem[]) =>
    items.filter((f) => f.status === "pending"),
);

export const selectReadyForDispatchFulfilments = createSelector([selectFulfilments], (items: FulfilmentListItem[]) =>
    items.filter((f) => f.status === "ready_for_dispatch"),
);