// frontend/src/store/suppliers/slices/bankAccount.slice.ts

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { bankAccountService } from "@/services/suppliers";
import type { SupplierBankAccount, SupplierBankAccountCreatePayload, SupplierBankAccountUpdatePayload, SupplierBankAccountSensitive } from "@/types/suppliers";
import type { BankAccountState } from "../types";

const initialState: BankAccountState = { items: [], detail: null, sensitive: null, loading: false, error: null, lastUpdated: null };

export const fetchBankAccounts = createAsyncThunk("suppliers/bankAccounts/fetchList", async ({ tenantSlug, supplierId, signal }: { tenantSlug: string; supplierId: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await bankAccountService.list(tenantSlug, supplierId, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchBankAccountDetail = createAsyncThunk("suppliers/bankAccounts/fetchDetail", async ({ tenantSlug, supplierId, id, signal }: { tenantSlug: string; supplierId: number; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await bankAccountService.get(tenantSlug, supplierId, id, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const fetchBankAccountSensitive = createAsyncThunk("suppliers/bankAccounts/fetchSensitive", async ({ tenantSlug, supplierId, id, signal }: { tenantSlug: string; supplierId: number; id: number; signal?: AbortSignal }, { rejectWithValue }) => {
    try { return await bankAccountService.getSensitive(tenantSlug, supplierId, id, { signal }); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const createBankAccount = createAsyncThunk("suppliers/bankAccounts/create", async ({ tenantSlug, supplierId, payload }: { tenantSlug: string; supplierId: number; payload: SupplierBankAccountCreatePayload }, { rejectWithValue }) => {
    try { return await bankAccountService.create(tenantSlug, supplierId, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const updateBankAccount = createAsyncThunk("suppliers/bankAccounts/update", async ({ tenantSlug, supplierId, id, payload }: { tenantSlug: string; supplierId: number; id: number; payload: SupplierBankAccountUpdatePayload }, { rejectWithValue }) => {
    try { return await bankAccountService.update(tenantSlug, supplierId, id, payload); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const deleteBankAccount = createAsyncThunk("suppliers/bankAccounts/delete", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { await bankAccountService.delete(tenantSlug, supplierId, id); return id; } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const restoreBankAccount = createAsyncThunk("suppliers/bankAccounts/restore", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await bankAccountService.restore(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const setPrimaryBankAccount = createAsyncThunk("suppliers/bankAccounts/setPrimary", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await bankAccountService.setPrimary(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const unsetPrimaryBankAccount = createAsyncThunk("suppliers/bankAccounts/unsetPrimary", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await bankAccountService.unsetPrimary(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});
export const verifyBankAccount = createAsyncThunk("suppliers/bankAccounts/verify", async ({ tenantSlug, supplierId, id }: { tenantSlug: string; supplierId: number; id: number }, { rejectWithValue }) => {
    try { return await bankAccountService.verify(tenantSlug, supplierId, id); } catch (error: unknown) { return rejectWithValue((error as Error).message); }
});

export const bankAccountSlice = createSlice({
    name: "suppliers/bankAccounts",
    initialState,
    reducers: { resetBankAccountState: () => initialState },
    extraReducers: (builder) => {
        const handleList = (thunk: any) => {
            builder.addCase(thunk.pending, (state: BankAccountState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: BankAccountState, action: any) => { state.loading = false; state.items = action.payload as never; state.lastUpdated = Date.now(); });
            builder.addCase(thunk.rejected, (state: BankAccountState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDetail = (thunk: any) => {
            builder.addCase(thunk.pending, (state: BankAccountState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: BankAccountState, action: any) => { state.loading = false; state.detail = action.payload as SupplierBankAccount; });
            builder.addCase(thunk.rejected, (state: BankAccountState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        const handleDelete = (thunk: any) => {
            builder.addCase(thunk.pending, (state: BankAccountState) => { state.loading = true; state.error = null; });
            builder.addCase(thunk.fulfilled, (state: BankAccountState, action: any) => {
                state.loading = false;
                state.items = state.items.filter((item) => item.id !== action.payload);
                if (state.detail && state.detail.id === action.payload) state.detail = null;
            });
            builder.addCase(thunk.rejected, (state: BankAccountState, action: any) => { state.loading = false; state.error = action.payload as string; });
        };
        handleList(fetchBankAccounts);
        handleDetail(fetchBankAccountDetail);
        handleDetail(createBankAccount);
        handleDetail(updateBankAccount);
        handleDetail(restoreBankAccount);
        handleDetail(setPrimaryBankAccount);
        handleDetail(unsetPrimaryBankAccount);
        handleDetail(verifyBankAccount);
        handleDelete(deleteBankAccount);

        builder.addCase(fetchBankAccountSensitive.pending, (state) => { state.loading = true; state.error = null; });
        builder.addCase(fetchBankAccountSensitive.fulfilled, (state, action) => { state.loading = false; state.sensitive = action.payload as SupplierBankAccountSensitive; });
        builder.addCase(fetchBankAccountSensitive.rejected, (state, action) => { state.loading = false; state.error = action.payload as string; });
    },
});
export const { resetBankAccountState } = bankAccountSlice.actions;
export default bankAccountSlice.reducer;