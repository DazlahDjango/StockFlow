// frontend/src/store/suppliers/selectors/quota.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectQuotaState = (state: RootState) => selectSuppliersState(state).quotas;

export const selectQuotaItems = (state: RootState) => selectItems(selectQuotaState(state));
export const selectQuotaSnapshot = (state: RootState) => selectQuotaState(state).snapshot;
export const selectQuotaDetail = (state: RootState) => selectDetail(selectQuotaState(state));
export const selectQuotaLoading = (state: RootState) => selectLoading(selectQuotaState(state));
export const selectQuotaError = (state: RootState) => selectError(selectQuotaState(state));
export const selectQuotaLastUpdated = (state: RootState) => selectLastUpdated(selectQuotaState(state));
export const selectQuotaIsEmpty = (state: RootState) => selectIsEmpty(selectQuotaState(state));
export const selectQuotaHasError = (state: RootState) => selectHasError(selectQuotaState(state));