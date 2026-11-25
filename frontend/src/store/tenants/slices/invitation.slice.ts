import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { InvitationTokenDto, TenantInvitation, TenantMembership } from "../../../types/tenants";
import { acceptInvitation, declineInvitation, listPendingInvitations, revokeInvitation } from "../../../services/tenants";
import { initialAsync, normalizeError } from "./thunk.helpers";

export type InvitationState = {
    items: TenantInvitation[];
    status: "idle" | "loading" | "success" | "error";
    error: string | null;
};

const initialState: InvitationState = { items: [], ...initialAsync };

export const fetchPendingInvitations = createAsyncThunk<TenantInvitation[], string, { rejectValue: string }>(
    "tenants/invitation/fetchPending",
    async (slug, { rejectWithValue }) => {
        try {
            return await listPendingInvitations(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const revokeInvitationThunk = createAsyncThunk<TenantInvitation, { slug: string; invitationId: number }, { rejectValue: string }>(
    "tenants/invitation/revoke",
    async ({ slug, invitationId }, { rejectWithValue }) => {
        try {
            return await revokeInvitation(slug, invitationId);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const acceptInvitationThunk = createAsyncThunk<TenantMembership, InvitationTokenDto, { rejectValue: string }>(
    "tenants/invitation/accept",
    async (payload, { rejectWithValue }) => {
        try {
            return await acceptInvitation(payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const declineInvitationThunk = createAsyncThunk<TenantInvitation, InvitationTokenDto, { rejectValue: string }>(
    "tenants/invitation/decline",
    async (payload, { rejectWithValue }) => {
        try {
            return await declineInvitation(payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

const invitationSlice = createSlice({
    name: "tenants/invitation",
    initialState,
    reducers: {
        clearInvitationError: (state) => {
            state.error = null;
        },
        clearInvitations: (state) => {
            state.items = [];
            state.status = "idle";
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchPendingInvitations.pending, (state) => {
                state.status = "loading";
                state.error = null;
            })
            .addCase(fetchPendingInvitations.fulfilled, (state, action) => {
                state.status = "success";
                state.items = action.payload;
            })
            .addCase(fetchPendingInvitations.rejected, (state, action) => {
                state.status = "error";
                state.error = action.payload ?? "Failed to load invitations";
            })
            .addCase(revokeInvitationThunk.fulfilled, (state, action) => {
                state.items = state.items.filter((entry) => entry.id !== action.payload.id);
            })
            .addCase(revokeInvitationThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to revoke invitation";
            })
            .addCase(acceptInvitationThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to accept invitation";
            })
            .addCase(declineInvitationThunk.fulfilled, (state, action) => {
                state.items = state.items.filter((entry) => entry.id !== action.payload.id);
            })
            .addCase(declineInvitationThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to decline invitation";
            });
    },
});

export const { clearInvitationError, clearInvitations } = invitationSlice.actions;
export default invitationSlice.reducer;