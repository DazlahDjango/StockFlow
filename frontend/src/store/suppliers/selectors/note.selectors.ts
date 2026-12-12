// frontend/src/store/suppliers/selectors/note.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectNoteState = (state: RootState) => selectSuppliersState(state).notes;

export const selectNoteItems = (state: RootState) => selectItems(selectNoteState(state));
export const selectNoteDetail = (state: RootState) => selectDetail(selectNoteState(state));
export const selectNoteLoading = (state: RootState) => selectLoading(selectNoteState(state));
export const selectNoteError = (state: RootState) => selectError(selectNoteState(state));
export const selectNoteLastUpdated = (state: RootState) => selectLastUpdated(selectNoteState(state));
export const selectNoteIsEmpty = (state: RootState) => selectIsEmpty(selectNoteState(state));
export const selectNoteHasError = (state: RootState) => selectHasError(selectNoteState(state));