import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { invitationService } from "@/services/accounts/invitation.service";
import { ApiError } from "@/services/accounts";
import type { InvitationAcceptPayload, InvitationSendPayload } from "@/types/accounts";
import type { AccountsState } from "../types";

type InvitationSliceState = AccountsState["invitations"];

const initialState: InvitationSliceState = { items: [], pagination: {}, loading: false, submitting: false, error: null, lastUpdated: null };

export const sendInvitationThunk = createAsyncThunk(
    "accounts/invitations/send",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: InvitationSendPayload }, { rejectWithValue }) => {
        try { return await invitationService.send(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const acceptInvitationThunk = createAsyncThunk(
    "accounts/invitations/accept",
    async ({ tenantSlug, payload }: { tenantSlug: string; payload: InvitationAcceptPayload }, { rejectWithValue }) => {
        try { return await invitationService.accept(tenantSlug, payload); }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

export const revokeInvitationThunk = createAsyncThunk(
    "accounts/invitations/revoke",
    async ({ tenantSlug, invitationId }: { tenantSlug: string; invitationId: string }, { rejectWithValue }) => {
        try { await invitationService.revoke(tenantSlug, invitationId); return invitationId; }
        catch (error) { return rejectWithValue(ApiError.fromUnknown(error)); }
    }
);

const invitationSlice = createSlice({
    name: "accounts/invitations",
    initialState,
    reducers: {},
    extraReducers: (builder) => {
        builder.addCase(sendInvitationThunk.fulfilled, (s, a) => {
            s.items.unshift(a.payload);
        });
        builder.addCase(revokeInvitationThunk.fulfilled, (s, a) => {
            const inv = s.items.find((i) => i.id === a.payload);
            if (inv) inv.status = "revoked";
        });
    },
});

export const invitationReducer = invitationSlice.reducer;