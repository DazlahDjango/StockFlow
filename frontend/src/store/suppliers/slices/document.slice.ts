// frontend/src/store/suppliers/slices/document.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { documentService } from "@/services/suppliers";
import type { SupplierDocument, SupplierDocumentCreatePayload, SupplierDocumentUpdatePayload, SupplierDocumentReplacePayload, SupplierDocumentRejectPayload } from "@/types/suppliers";
import type { DocumentState } from "../types";

const initialState: DocumentState = { items: [], detail: null, loading: false, error: null, lastUpdated: null };

export const fetchDocuments = createAsyncThunk("suppliers/documents/fetchList", async ({ tenantSlug, supplierId, signal }: { tenantSlug: string; supplierId: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await documentService.list(tenantSlug, supplierId, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchDocumentDetail = createAsyncThunk("suppliers/documents/fetchDetail", async ({ tenantSlug, supplierId, id, signal }: { tenantSlug: string; supplierId: number; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await documentService.get(tenantSlug, supplierId, id, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const createDocument = createAsyncThunk("suppliers/documents/create", async ({ tenantSlug, supplierId, payload }: { tenantSlug: string; supplierId: number; payload: SupplierDocumentCreatePayload }, { rejectWithValue }) => {
    try { return await documentService.create(tenantSlug, supplierId, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const updateDocument = createAsyncThunk("suppliers/documents/update", async ({ tenantSlug, supplierId, id, payload }: { tenantSlug: string; supplierId: number; id: number; payload: SupplierDocumentUpdatePayload }, { rejectWithValue }) => {
    try { return await documentService.update(tenantSlug, supplierId, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const deleteDocument = createAsyncThunk("suppliers/documents/delete", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { await documentService.delete(tenantSlug, supplierId, id); return id; } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const restoreDocument = createAsyncThunk("suppliers/documents/restore", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await documentService.restore(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const replaceDocument = createAsyncThunk("suppliers/documents/replace", async ({ tenantSlug, supplierId, id, payload }: { tenantSlug: string; supplierId: number; id: number; payload: SupplierDocumentReplacePayload }, { rejectWithValue }) => {
    try { return await documentService.replace(tenantSlug, supplierId, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const approveDocument = createAsyncThunk("suppliers/documents/approve", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await documentService.approve(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const rejectDocument = createAsyncThunk("suppliers/documents/reject", async ({ tenantSlug, supplierId, id, payload }: { tenantSlug: string; supplierId: number; id: number; payload: SupplierDocumentRejectPayload }, { rejectWithValue }) => {
    try { return await documentService.reject(tenantSlug, supplierId, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const expireDocument = createAsyncThunk("suppliers/documents/expire", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await documentService.expire(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const verifyDocument = createAsyncThunk("suppliers/documents/verify", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await documentService.verify(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const documentSlice = createSlice({
    name: "suppliers/documents",
    initialState,
    reducers: { resetDocumentState: () => initialState },
    extraReducers: (builder) => {
        const handleList = (thunk: any) => {
            builder.addCase(thunk.pending, (state: DocumentState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: DocumentState, action: any) => { state.loading = false; state.items = action.payload as never; state.lastUpdated = Date.now(); });
            builder.addCase(thunk.rejected, (state: DocumentState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDetail = (thunk: any) => {
            builder.addCase(thunk.pending, (state: DocumentState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: DocumentState, action: any) => { state.loading = false; state.detail = action.payload as SupplierDocument; });
            builder.addCase(thunk.rejected, (state: DocumentState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDelete = (thunk: any) => {
            builder.addCase(thunk.pending, (state: DocumentState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: DocumentState, action: any) => {
                state.loading = false;
                state.items = state.items.filter((item) => item.id !== action.payload);
                if (state.detail && state.detail.id === action.payload) state.detail = null;
            });
            builder.addCase(thunk.rejected, (state: DocumentState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        handleList(fetchDocuments);
        handleDetail(fetchDocumentDetail);
        handleDetail(createDocument);
        handleDetail(updateDocument);
        handleDetail(restoreDocument);
        handleDetail(replaceDocument);
        handleDetail(approveDocument);
        handleDetail(rejectDocument);
        handleDetail(expireDocument);
        handleDetail(verifyDocument);
        handleDelete(deleteDocument);
    },
});
export const { resetDocumentState } = documentSlice.actions;
export default documentSlice.reducer;