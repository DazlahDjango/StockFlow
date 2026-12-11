// frontend/src/store/sales/note.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { salesNoteService } from "@/services/sales";
import type { SalesNote, SalesNoteCreatePayload, SalesNoteFilters, SalesNoteListItem, SalesNoteUpdatePayload } from "@/types/sales";
import type { SalesDetailState, SalesEntityState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchNotes = createAsyncThunk<PaginatedPayload<SalesNoteListItem>, { tenantSlug: string; filters?: SalesNoteFilters }>(
    "sales/notes/fetchList",
    async ({ tenantSlug, filters }) => salesNoteService.list(tenantSlug, filters ?? {}),
);

export const fetchNote = createAsyncThunk<SalesNote, { tenantSlug: string; noteId: string }>(
    "sales/notes/fetchDetail",
    async ({ tenantSlug, noteId }) => salesNoteService.get(tenantSlug, noteId),
);

export const createNote = createAsyncThunk<SalesNote, { tenantSlug: string; payload: SalesNoteCreatePayload }>(
    "sales/notes/create",
    async ({ tenantSlug, payload }) => salesNoteService.create(tenantSlug, payload),
);

export const updateNote = createAsyncThunk<SalesNote, { tenantSlug: string; noteId: string; payload: SalesNoteUpdatePayload }>(
    "sales/notes/update",
    async ({ tenantSlug, noteId, payload }) => salesNoteService.update(tenantSlug, noteId, payload),
);

export const deleteNote = createAsyncThunk<void, { tenantSlug: string; noteId: string }>(
    "sales/notes/delete",
    async ({ tenantSlug, noteId }) => salesNoteService.remove(tenantSlug, noteId),
);

export const pinNote = createAsyncThunk<SalesNote, { tenantSlug: string; noteId: string }>(
    "sales/notes/pin",
    async ({ tenantSlug, noteId }) => salesNoteService.pin(tenantSlug, noteId),
);

export const unpinNote = createAsyncThunk<SalesNote, { tenantSlug: string; noteId: string }>(
    "sales/notes/unpin",
    async ({ tenantSlug, noteId }) => salesNoteService.unpin(tenantSlug, noteId),
);

interface NoteSliceState {
    notes: SalesEntityState<SalesNote, SalesNoteListItem>;
    noteDetail: SalesDetailState<SalesNote>;
}

const initialState: NoteSliceState = {
    notes: emptyEntityState<SalesNote, SalesNoteListItem>(),
    noteDetail: emptyDetailState<SalesNote>(),
};

const applyNoteMutation = (state: NoteSliceState, payload: SalesNote): void => {
    state.noteDetail.data = payload;
    state.noteDetail.lastUpdated = Date.now();
    state.notes.byId[payload.id] = payload;
    const idx = state.notes.items.findIndex((n) => n.id === payload.id);
    if (idx >= 0) {
        state.notes.items[idx] = { ...state.notes.items[idx], ...payload } as SalesNoteListItem;
    }
};

export const noteSlice = createSlice({
    name: "salesNotes",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchNotes.pending, (state) => applyLoading(state.notes))
            .addCase(fetchNotes.fulfilled, (state, action) => applyPaginated<SalesNote, SalesNoteListItem>(state.notes, action))
            .addCase(fetchNotes.rejected, (state, action) => applyError(state.notes, action.error.message ?? "Failed to fetch notes"))

            .addCase(fetchNote.pending, (state) => applyLoading(state.noteDetail))
            .addCase(fetchNote.fulfilled, (state, action) => applyDetail(state.noteDetail, action))
            .addCase(fetchNote.rejected, (state, action) => applyError(state.noteDetail, action.error.message ?? "Failed to fetch note"))

            .addCase(createNote.fulfilled, (state, action) => applyNoteMutation(state, action.payload))
            .addCase(updateNote.fulfilled, (state, action) => applyNoteMutation(state, action.payload))
            .addCase(pinNote.fulfilled, (state, action) => applyNoteMutation(state, action.payload))
            .addCase(unpinNote.fulfilled, (state, action) => applyNoteMutation(state, action.payload))

            .addCase(deleteNote.fulfilled, (state, action) => {
                state.notes.items = state.notes.items.filter((n) => n.id !== action.meta.arg.noteId);
                delete state.notes.byId[action.meta.arg.noteId];
                state.noteDetail.data = null;
            });
    },
});

export default noteSlice.reducer;