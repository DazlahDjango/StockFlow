// frontend/src/store/suppliers/slices/note.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { noteService } from "@/services/suppliers";
import type { SupplierNote, SupplierNoteCreatePayload, SupplierNoteUpdatePayload, SupplierNoteVisibilityPayload } from "@/types/suppliers";
import type { NoteState } from "../types";

const initialState: NoteState = { items: [], detail: null, loading: false, error: null, lastUpdated: null };

export const fetchNotes = createAsyncThunk("suppliers/notes/fetchList", async ({ tenantSlug, supplierId, signal }: { tenantSlug: string; supplierId: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await noteService.list(tenantSlug, supplierId, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchNoteDetail = createAsyncThunk("suppliers/notes/fetchDetail", async ({ tenantSlug, supplierId, id, signal }: { tenantSlug: string; supplierId: number; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await noteService.get(tenantSlug, supplierId, id, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const createNote = createAsyncThunk("suppliers/notes/create", async ({ tenantSlug, supplierId, payload }: { tenantSlug: string; supplierId: number; payload: SupplierNoteCreatePayload }, { rejectWithValue }) => {
    try { return await noteService.create(tenantSlug, supplierId, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const updateNote = createAsyncThunk("suppliers/notes/update", async ({ tenantSlug, supplierId, id, payload }: { tenantSlug: string; supplierId: number; id: number; payload: SupplierNoteUpdatePayload }, { rejectWithValue }) => {
    try { return await noteService.update(tenantSlug, supplierId, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const deleteNote = createAsyncThunk("suppliers/notes/delete", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { await noteService.delete(tenantSlug, supplierId, id); return id; } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const restoreNote = createAsyncThunk("suppliers/notes/restore", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await noteService.restore(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const pinNote = createAsyncThunk("suppliers/notes/pin", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await noteService.pin(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const unpinNote = createAsyncThunk("suppliers/notes/unpin", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await noteService.unpin(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const changeNoteVisibility = createAsyncThunk("suppliers/notes/visibility", async ({ tenantSlug, supplierId, id, payload }: { tenantSlug: string; supplierId: number; id: number; payload: SupplierNoteVisibilityPayload }, { rejectWithValue }) => {
    try { return await noteService.changeVisibility(tenantSlug, supplierId, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const noteSlice = createSlice({
    name: "suppliers/notes",
    initialState,
    reducers: { resetNoteState: () => initialState },
    extraReducers: (builder) => {
        const handleList = (thunk: any) => {
            builder.addCase(thunk.pending, (state: NoteState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: NoteState, action: any) => { state.loading = false; state.items = action.payload as never; state.lastUpdated = Date.now(); });
            builder.addCase(thunk.rejected, (state: NoteState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDetail = (thunk: any) => {
            builder.addCase(thunk.pending, (state: NoteState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: NoteState, action: any) => { state.loading = false; state.detail = action.payload as SupplierNote; });
            builder.addCase(thunk.rejected, (state: NoteState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDelete = (thunk: any) => {
            builder.addCase(thunk.pending, (state: NoteState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: NoteState, action: any) => {
                state.loading = false;
                state.items = state.items.filter((item) => item.id !== action.payload);
                if (state.detail && state.detail.id === action.payload) state.detail = null;
            });
            builder.addCase(thunk.rejected, (state: NoteState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        handleList(fetchNotes);
        handleDetail(fetchNoteDetail);
        handleDetail(createNote);
        handleDetail(updateNote);
        handleDetail(restoreNote);
        handleDetail(pinNote);
        handleDetail(unpinNote);
        handleDetail(changeNoteVisibility);
        handleDelete(deleteNote);
    },
});
export const { resetNoteState } = noteSlice.actions;
export default noteSlice.reducer;