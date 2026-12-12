// frontend/src/store/suppliers/selectors/contact.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectContactState = (state: RootState) => selectSuppliersState(state).contacts;

export const selectContactItems = (state: RootState) => selectItems(selectContactState(state));
export const selectContactDetail = (state: RootState) => selectDetail(selectContactState(state));
export const selectContactLoading = (state: RootState) => selectLoading(selectContactState(state));
export const selectContactError = (state: RootState) => selectError(selectContactState(state));
export const selectContactLastUpdated = (state: RootState) => selectLastUpdated(selectContactState(state));
export const selectContactIsEmpty = (state: RootState) => selectIsEmpty(selectContactState(state));
export const selectContactHasError = (state: RootState) => selectHasError(selectContactState(state));