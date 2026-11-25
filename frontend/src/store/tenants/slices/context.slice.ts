import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { TenantContextResponse } from "../../../types/tenants";
import { getTenantContext } from "../../../services/tenants";
import { initialAsync, normalizeError } from "./thunk.helpers";

export type ContextState = {
    current: TenantContextResponse | null;
    status: "idle" | "loading" | "success" | "error";
    error: string | null;
};

const initialState: ContextState = { current: null, ...initialAsync };

export const fetchTenantContext = createAsyncThunk<TenantContextResponse, string, { rejectValue: string }>(
    "tenants/context/fetch",
    async (slug, { rejectWithValue }) => {
        try {
            return await getTenantContext(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

const contextSlice = createSlice({
    name: "tenants/context",
    initialState,
    reducers: {
        clearContext: (state) => {
            state.current = null;
            state.status = "idle";
            state.error = null;
        },
        clearContextError: (state) => {
            state.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchTenantContext.pending, (state) => {
                state.status = "loading";
                state.error = null;
            })
            .addCase(fetchTenantContext.fulfilled, (state, action) => {
                state.status = "success";
                state.current = action.payload;
            })
            .addCase(fetchTenantContext.rejected, (state, action) => {
                state.status = "error";
                state.error = action.payload ?? "Failed to load tenant context";
            });
    },
});

export const { clearContext, clearContextError } = contextSlice.actions;
export default contextSlice.reducer;