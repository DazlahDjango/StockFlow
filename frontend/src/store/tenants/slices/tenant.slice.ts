import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { CreateTenantDto, Tenant, TransferOwnershipDto, UpdateTenantDto } from "../../../types/tenants";
import { activateTenant, archiveTenant, createTenant, getTenant, listTenants, suspendTenant, transferOwnership, updateTenant } from "../../../services/tenants";
import { initialAsync, normalizeError } from "./thunk.helpers";

export type TenantState = {
    items: Tenant[];
    current: Tenant | null;
    status: "idle" | "loading" | "success" | "error";
    error: string | null;
};

const initialState: TenantState = { items: [], current: null, ...initialAsync };

export const fetchTenants = createAsyncThunk<Tenant[], void, { rejectValue: string }>(
    "tenants/tenant/fetchAll",
    async (_, { rejectWithValue }) => {
        try {
            return await listTenants();
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const fetchTenant = createAsyncThunk<Tenant, string, { rejectValue: string }>(
    "tenants/tenant/fetchOne",
    async (slug, { rejectWithValue }) => {
        try {
            return await getTenant(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const createTenantThunk = createAsyncThunk<Tenant, CreateTenantDto, { rejectValue: string }>(
    "tenants/tenant/create",
    async (payload, { rejectWithValue }) => {
        try {
            return await createTenant(payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const updateTenantThunk = createAsyncThunk<Tenant, { slug: string; payload: UpdateTenantDto }, { rejectValue: string }>(
    "tenants/tenant/update",
    async ({ slug, payload }, { rejectWithValue }) => {
        try {
            return await updateTenant(slug, payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const activateTenantThunk = createAsyncThunk<Tenant, string, { rejectValue: string }>(
    "tenants/tenant/activate",
    async (slug, { rejectWithValue }) => {
        try {
            return await activateTenant(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const suspendTenantThunk = createAsyncThunk<Tenant, string, { rejectValue: string }>(
    "tenants/tenant/suspend",
    async (slug, { rejectWithValue }) => {
        try {
            return await suspendTenant(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const archiveTenantThunk = createAsyncThunk<Tenant, string, { rejectValue: string }>(
    "tenants/tenant/archive",
    async (slug, { rejectWithValue }) => {
        try {
            return await archiveTenant(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const transferOwnershipThunk = createAsyncThunk<Tenant, { slug: string; payload: TransferOwnershipDto }, { rejectValue: string }>(
    "tenants/tenant/transferOwnership",
    async ({ slug, payload }, { rejectWithValue }) => {
        try {
            return await transferOwnership(slug, payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

const upsertTenant = (items: Tenant[], tenant: Tenant): Tenant[] => {
    const index = items.findIndex((entry) => entry.id === tenant.id);
    if (index === -1) return [...items, tenant];
    const next = items.slice();
    next[index] = tenant;
    return next;
};

const tenantSlice = createSlice({
    name: "tenants/tenant",
    initialState,
    reducers: {
        clearCurrentTenant: (state) => {
            state.current = null;
        },
        clearTenantError: (state) => {
            state.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchTenants.pending, (state) => {
                state.status = "loading";
                state.error = null;
            })
            .addCase(fetchTenants.fulfilled, (state, action) => {
                state.status = "success";
                state.items = action.payload;
            })
            .addCase(fetchTenants.rejected, (state, action) => {
                state.status = "error";
                state.error = action.payload ?? "Failed to load tenants";
            })
            .addCase(fetchTenant.pending, (state) => {
                state.status = "loading";
                state.error = null;
            })
            .addCase(fetchTenant.fulfilled, (state, action) => {
                state.status = "success";
                state.current = action.payload;
                state.items = upsertTenant(state.items, action.payload);
            })
            .addCase(fetchTenant.rejected, (state, action) => {
                state.status = "error";
                state.error = action.payload ?? "Failed to load tenant";
            })
            .addCase(createTenantThunk.fulfilled, (state, action) => {
                state.items = [...state.items, action.payload];
                state.current = action.payload;
            })
            .addCase(createTenantThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to create tenant";
            })
            .addCase(updateTenantThunk.fulfilled, (state, action) => {
                state.current = action.payload;
                state.items = upsertTenant(state.items, action.payload);
            })
            .addCase(updateTenantThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to update tenant";
            })
            .addCase(activateTenantThunk.fulfilled, (state, action) => {
                state.current = action.payload;
                state.items = upsertTenant(state.items, action.payload);
            })
            .addCase(suspendTenantThunk.fulfilled, (state, action) => {
                state.current = action.payload;
                state.items = upsertTenant(state.items, action.payload);
            })
            .addCase(archiveTenantThunk.fulfilled, (state, action) => {
                state.current = action.payload;
                state.items = upsertTenant(state.items, action.payload);
            })
            .addCase(transferOwnershipThunk.fulfilled, (state, action) => {
                state.current = action.payload;
                state.items = upsertTenant(state.items, action.payload);
            })
            .addCase(activateTenantThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to activate tenant";
            })
            .addCase(suspendTenantThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to suspend tenant";
            })
            .addCase(archiveTenantThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to archive tenant";
            })
            .addCase(transferOwnershipThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to transfer ownership";
            });
    },
});

export const { clearCurrentTenant, clearTenantError } = tenantSlice.actions;
export default tenantSlice.reducer;