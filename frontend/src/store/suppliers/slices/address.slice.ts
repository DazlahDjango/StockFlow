// frontend/src/store/suppliers/slices/address.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { addressService } from "@/services/suppliers";
import type { SupplierAddress, SupplierAddressCreatePayload, SupplierAddressUpdatePayload } from "@/types/suppliers";
import type { AddressState } from "../types";

const initialState: AddressState = { items: [], detail: null, loading: false, error: null, lastUpdated: null };

export const fetchAddresses = createAsyncThunk("suppliers/addresses/fetchList", async ({ tenantSlug, supplierId, signal }: { tenantSlug: string; supplierId: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await addressService.list(tenantSlug, supplierId, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchAddressDetail = createAsyncThunk("suppliers/addresses/fetchDetail", async ({ tenantSlug, supplierId, id, signal }: { tenantSlug: string; supplierId: number; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await addressService.get(tenantSlug, supplierId, id, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const createAddress = createAsyncThunk("suppliers/addresses/create", async ({ tenantSlug, supplierId, payload }: { tenantSlug: string; supplierId: number; payload: SupplierAddressCreatePayload }, { rejectWithValue }) => {
    try { return await addressService.create(tenantSlug, supplierId, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const updateAddress = createAsyncThunk("suppliers/addresses/update", async ({ tenantSlug, supplierId, id, payload }: { tenantSlug: string; supplierId: number; id: number; payload: SupplierAddressUpdatePayload }, { rejectWithValue }) => {
    try { return await addressService.update(tenantSlug, supplierId, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const deleteAddress = createAsyncThunk("suppliers/addresses/delete", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { await addressService.delete(tenantSlug, supplierId, id); return id; } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const restoreAddress = createAsyncThunk("suppliers/addresses/restore", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await addressService.restore(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const setDefaultAddress = createAsyncThunk("suppliers/addresses/setDefault", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await addressService.setDefault(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const unsetDefaultAddress = createAsyncThunk("suppliers/addresses/unsetDefault", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await addressService.unsetDefault(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const addressSlice = createSlice({
    name: "suppliers/addresses",
    initialState,
    reducers: { resetAddressState: () => initialState },
    extraReducers: (builder) => {
        const handleList = (thunk: any) => {
            builder.addCase(thunk.pending, (state: AddressState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: AddressState, action: any) => { state.loading = false; state.items = action.payload as never; state.lastUpdated = Date.now(); });
            builder.addCase(thunk.rejected, (state: AddressState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDetail = (thunk: any) => {
            builder.addCase(thunk.pending, (state: AddressState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: AddressState, action: any) => { state.loading = false; state.detail = action.payload as SupplierAddress; });
            builder.addCase(thunk.rejected, (state: AddressState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDelete = (thunk: any) => {
            builder.addCase(thunk.pending, (state: AddressState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: AddressState, action: any) => {
                state.loading = false;
                state.items = state.items.filter((item) => item.id !== action.payload);
                if (state.detail && state.detail.id === action.payload) state.detail = null;
            });
            builder.addCase(thunk.rejected, (state: AddressState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        handleList(fetchAddresses);
        handleDetail(fetchAddressDetail);
        handleDetail(createAddress);
        handleDetail(updateAddress);
        handleDetail(restoreAddress);
        handleDetail(setDefaultAddress);
        handleDetail(unsetDefaultAddress);
        handleDelete(deleteAddress);
    },
});
export const { resetAddressState } = addressSlice.actions;
export default addressSlice.reducer;