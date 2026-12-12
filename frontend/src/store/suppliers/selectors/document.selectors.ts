// frontend/src/store/suppliers/selectors/document.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectDocumentState = (state: RootState) => selectSuppliersState(state).documents;

export const selectDocumentItems = (state: RootState) => selectItems(selectDocumentState(state));
export const selectDocumentDetail = (state: RootState) => selectDetail(selectDocumentState(state));
export const selectDocumentLoading = (state: RootState) => selectLoading(selectDocumentState(state));
export const selectDocumentError = (state: RootState) => selectError(selectDocumentState(state));
export const selectDocumentLastUpdated = (state: RootState) => selectLastUpdated(selectDocumentState(state));
export const selectDocumentIsEmpty = (state: RootState) => selectIsEmpty(selectDocumentState(state));
export const selectDocumentHasError = (state: RootState) => selectHasError(selectDocumentState(state));