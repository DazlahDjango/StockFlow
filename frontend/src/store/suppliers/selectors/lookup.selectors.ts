// frontend/src/store/suppliers/selectors/lookup.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectLookupState = (state: RootState) => selectSuppliersState(state).lookup;

export const selectLookupItems = (state: RootState) => selectItems(selectLookupState(state));
export const selectLookupSearchResults = (state: RootState) => selectLookupState(state).searchResults;
export const selectLookupCachedSummaries = (state: RootState) => selectLookupState(state).cachedSummaries;
export const selectLookupLoading = (state: RootState) => selectLoading(selectLookupState(state));
export const selectLookupError = (state: RootState) => selectError(selectLookupState(state));
export const selectLookupLastUpdated = (state: RootState) => selectLastUpdated(selectLookupState(state));
export const selectLookupIsEmpty = (state: RootState) => selectIsEmpty(selectLookupState(state));
export const selectLookupHasError = (state: RootState) => selectHasError(selectLookupState(state));