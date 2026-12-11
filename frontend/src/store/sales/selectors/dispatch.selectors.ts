// frontend/src/store/sales/selectors/dispatch.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { DispatchListItem } from "@/types/sales";
import * as base from "./base.selectors";

export const selectDispatchState = (state: RootState) => state.sales.dispatches.dispatches;
export const selectDispatchDetailState = (state: RootState) => state.sales.dispatches.dispatchDetail;

export const selectDispatches = (state: RootState) => base.selectItems(selectDispatchState(state));
export const selectDispatchMeta = (state: RootState) => base.selectMeta(selectDispatchState(state));
export const selectDispatchesLoading = (state: RootState) => base.selectLoading(selectDispatchState(state));
export const selectDispatchById = (state: RootState, id: string) => base.selectById(selectDispatchState(state), id);

export const selectDispatchDetail = (state: RootState) => base.selectEntity(selectDispatchDetailState(state));
export const selectDispatchDetailLoading = (state: RootState) => base.selectLoading(selectDispatchDetailState(state));

export const selectInTransitDispatches = createSelector([selectDispatches], (items: DispatchListItem[]) =>
    items.filter((d) => d.status === "in_transit"),
);