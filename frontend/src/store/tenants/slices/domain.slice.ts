import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { CreateDomainDto, TenantDomain, VerifyDomainDto } from "../../../types/tenants";
import { createDomain, deleteDomain, listDomains, verifyDomain } from "../../../services/tenants";
import { initialAsync, normalizeError } from "./thunk.helpers";

export type DomainState = {
    items: TenantDomain[];
    status: "idle" | "loading" | "success" | "error";
    error: string | null;
};

const initialState: DomainState = { items: [], ...initialAsync };

export const fetchDomains = createAsyncThunk<TenantDomain[], string, { rejectValue: string }>(
    "tenants/domain/fetchAll",
    async (slug, { rejectWithValue }) => {
        try {
            return await listDomains(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const createDomainThunk = createAsyncThunk<TenantDomain, { slug: string; payload: CreateDomainDto }, { rejectValue: string }>(
    "tenants/domain/create",
    async ({ slug, payload }, { rejectWithValue }) => {
        try {
            return await createDomain(slug, payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const verifyDomainThunk = createAsyncThunk<TenantDomain, { slug: string; domainId: number; payload: VerifyDomainDto }, { rejectValue: string }>(
    "tenants/domain/verify",
    async ({ slug, domainId, payload }, { rejectWithValue }) => {
        try {
            return await verifyDomain(slug, domainId, payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const deleteDomainThunk = createAsyncThunk<number, { slug: string; domainId: number }, { rejectValue: string }>(
    "tenants/domain/delete",
    async ({ slug, domainId }, { rejectWithValue }) => {
        try {
            await deleteDomain(slug, domainId);
            return domainId;
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

const upsertDomain = (items: TenantDomain[], domain: TenantDomain): TenantDomain[] => {
    const index = items.findIndex((entry) => entry.id === domain.id);
    if (index === -1) return [...items, domain];
    const next = items.slice();
    next[index] = domain;
    return next;
};

const domainSlice = createSlice({
    name: "tenants/domain",
    initialState,
    reducers: {
        clearDomainError: (state) => {
            state.error = null;
        },
        clearDomains: (state) => {
            state.items = [];
            state.status = "idle";
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchDomains.pending, (state) => {
                state.status = "loading";
                state.error = null;
            })
            .addCase(fetchDomains.fulfilled, (state, action) => {
                state.status = "success";
                state.items = action.payload;
            })
            .addCase(fetchDomains.rejected, (state, action) => {
                state.status = "error";
                state.error = action.payload ?? "Failed to load domains";
            })
            .addCase(createDomainThunk.fulfilled, (state, action) => {
                state.items = upsertDomain(state.items, action.payload);
            })
            .addCase(createDomainThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to create domain";
            })
            .addCase(verifyDomainThunk.fulfilled, (state, action) => {
                state.items = upsertDomain(state.items, action.payload);
            })
            .addCase(verifyDomainThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to verify domain";
            })
            .addCase(deleteDomainThunk.fulfilled, (state, action) => {
                state.items = state.items.filter((entry) => entry.id !== action.payload);
            })
            .addCase(deleteDomainThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to delete domain";
            });
    },
});

export const { clearDomainError, clearDomains } = domainSlice.actions;
export default domainSlice.reducer;