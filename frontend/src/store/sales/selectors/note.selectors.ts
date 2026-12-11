// frontend/src/store/sales/selectors/note.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { SalesNoteListItem } from "@/types/sales";
import * as base from "./base.selectors";

export const selectNoteState = (state: RootState) => state.sales.notes.notes;
export const selectNoteDetailState = (state: RootState) => state.sales.notes.noteDetail;

export const selectNotes = (state: RootState) => base.selectItems(selectNoteState(state));
export const selectNoteMeta = (state: RootState) => base.selectMeta(selectNoteState(state));
export const selectNotesLoading = (state: RootState) => base.selectLoading(selectNoteState(state));
export const selectNoteById = (state: RootState, id: string) => base.selectById(selectNoteState(state), id);

export const selectNoteDetail = (state: RootState) => base.selectEntity(selectNoteDetailState(state));
export const selectNoteDetailLoading = (state: RootState) => base.selectLoading(selectNoteDetailState(state));

export const selectPinnedNotes = createSelector([selectNotes], (items: SalesNoteListItem[]) =>
    items.filter((n) => n.pinned),
);

export const selectNotesByOrder = (state: RootState, orderId: string) =>
    selectNotes(state).filter((n) => n.order_id === orderId);

export const selectNotesByCustomer = (state: RootState, customerId: string) =>
    selectNotes(state).filter((n) => n.customer_id === customerId);