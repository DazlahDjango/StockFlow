// frontend/src/store/suppliers/slices/contact.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { contactService } from "@/services/suppliers";
import type { SupplierContact, SupplierContactCreatePayload, SupplierContactUpdatePayload } from "@/types/suppliers";
import type { ContactState } from "../types";

const initialState: ContactState = { items: [], detail: null, loading: false, error: null, lastUpdated: null };

export const fetchContacts = createAsyncThunk("suppliers/contacts/fetchList", async ({ tenantSlug, supplierId, signal }: { tenantSlug: string; supplierId: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await contactService.list(tenantSlug, supplierId, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const fetchContactDetail = createAsyncThunk("suppliers/contacts/fetchDetail", async ({ tenantSlug, supplierId, id, signal }: { tenantSlug: string; supplierId: number; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await contactService.get(tenantSlug, supplierId, id, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const createContact = createAsyncThunk("suppliers/contacts/create", async ({ tenantSlug, supplierId, payload }: { tenantSlug: string; supplierId: number; payload: SupplierContactCreatePayload }, { rejectWithValue }) => {
    try { return await contactService.create(tenantSlug, supplierId, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const updateContact = createAsyncThunk("suppliers/contacts/update", async ({ tenantSlug, supplierId, id, payload }: { tenantSlug: string; supplierId: number; id: number; payload: SupplierContactUpdatePayload }, { rejectWithValue }) => {
    try { return await contactService.update(tenantSlug, supplierId, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const deleteContact = createAsyncThunk("suppliers/contacts/delete", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { await contactService.delete(tenantSlug, supplierId, id); return id; } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const restoreContact = createAsyncThunk("suppliers/contacts/restore", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await contactService.restore(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const setPrimaryContact = createAsyncThunk("suppliers/contacts/setPrimary", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await contactService.setPrimary(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const unsetPrimaryContact = createAsyncThunk("suppliers/contacts/unsetPrimary", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await contactService.unsetPrimary(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const contactSlice = createSlice({
    name: "suppliers/contacts",
    initialState,
    reducers: { resetContactState: () => initialState },
    extraReducers: (builder) => {
        const handleList = (thunk: any) => {
            builder.addCase(thunk.pending, (state: ContactState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: ContactState, action: any) => { state.loading = false; state.items = action.payload as never; state.lastUpdated = Date.now(); });
            builder.addCase(thunk.rejected, (state: ContactState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDetail = (thunk: any) => {
            builder.addCase(thunk.pending, (state: ContactState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: ContactState, action: any) => { state.loading = false; state.detail = action.payload as SupplierContact; });
            builder.addCase(thunk.rejected, (state: ContactState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDelete = (thunk: any) => {
            builder.addCase(thunk.pending, (state: ContactState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: ContactState, action: any) => {
                state.loading = false;
                state.items = state.items.filter((item) => item.id !== action.payload);
                if (state.detail && state.detail.id === action.payload) state.detail = null;
            });
            builder.addCase(thunk.rejected, (state: ContactState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        handleList(fetchContacts);
        handleDetail(fetchContactDetail);
        handleDetail(createContact);
        handleDetail(updateContact);
        handleDetail(restoreContact);
        handleDetail(setPrimaryContact);
        handleDetail(unsetPrimaryContact);
        handleDelete(deleteContact);
    },
});
export const { resetContactState } = contactSlice.actions;
export default contactSlice.reducer;