// frontend/src/store/suppliers/selectors/setting.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectSettingState = (state: RootState) => selectSuppliersState(state).settings;

export const selectSettingItems = (state: RootState) => selectItems(selectSettingState(state));
export const selectSettingDetail = (state: RootState) => selectDetail(selectSettingState(state));
export const selectSettingLoading = (state: RootState) => selectLoading(selectSettingState(state));
export const selectSettingError = (state: RootState) => selectError(selectSettingState(state));
export const selectSettingLastUpdated = (state: RootState) => selectLastUpdated(selectSettingState(state));
export const selectSettingIsEmpty = (state: RootState) => selectIsEmpty(selectSettingState(state));
export const selectSettingHasError = (state: RootState) => selectHasError(selectSettingState(state));