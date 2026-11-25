import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import type { ChangeMemberRoleDto, InviteMemberDto, TenantInvitation, TenantMembership } from "../../../types/tenants";
import { changeMemberRole, getMember, inviteMember, listMembers, reactivateMember, removeMember, suspendMember } from "../../../services/tenants";
import { initialAsync, normalizeError } from "./thunk.helpers";

export type MembershipState = {
    items: TenantMembership[];
    current: TenantMembership | null;
    status: "idle" | "loading" | "success" | "error";
    error: string | null;
};

const initialState: MembershipState = { items: [], current: null, ...initialAsync };

export const fetchMembers = createAsyncThunk<TenantMembership[], string, { rejectValue: string }>(
    "tenants/membership/fetchAll",
    async (slug, { rejectWithValue }) => {
        try {
            return await listMembers(slug);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const fetchMember = createAsyncThunk<TenantMembership, { slug: string; membershipId: number }, { rejectValue: string }>(
    "tenants/membership/fetchOne",
    async ({ slug, membershipId }, { rejectWithValue }) => {
        try {
            return await getMember(slug, membershipId);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const inviteMemberThunk = createAsyncThunk<TenantInvitation, { slug: string; payload: InviteMemberDto }, { rejectValue: string }>(
    "tenants/membership/invite",
    async ({ slug, payload }, { rejectWithValue }) => {
        try {
            return await inviteMember(slug, payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const changeMemberRoleThunk = createAsyncThunk<TenantMembership, { slug: string; membershipId: number; payload: ChangeMemberRoleDto }, { rejectValue: string }>(
    "tenants/membership/changeRole",
    async ({ slug, membershipId, payload }, { rejectWithValue }) => {
        try {
            return await changeMemberRole(slug, membershipId, payload);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const suspendMemberThunk = createAsyncThunk<TenantMembership, { slug: string; membershipId: number }, { rejectValue: string }>(
    "tenants/membership/suspend",
    async ({ slug, membershipId }, { rejectWithValue }) => {
        try {
            return await suspendMember(slug, membershipId);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const reactivateMemberThunk = createAsyncThunk<TenantMembership, { slug: string; membershipId: number }, { rejectValue: string }>(
    "tenants/membership/reactivate",
    async ({ slug, membershipId }, { rejectWithValue }) => {
        try {
            return await reactivateMember(slug, membershipId);
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

export const removeMemberThunk = createAsyncThunk<number, { slug: string; membershipId: number }, { rejectValue: string }>(
    "tenants/membership/remove",
    async ({ slug, membershipId }, { rejectWithValue }) => {
        try {
            await removeMember(slug, membershipId);
            return membershipId;
        } catch (error) {
            return rejectWithValue(normalizeError(error));
        }
    },
);

const upsertMembership = (items: TenantMembership[], membership: TenantMembership): TenantMembership[] => {
    const index = items.findIndex((entry) => entry.id === membership.id);
    if (index === -1) return [...items, membership];
    const next = items.slice();
    next[index] = membership;
    return next;
};

const membershipSlice = createSlice({
    name: "tenants/membership",
    initialState,
    reducers: {
        clearCurrentMember: (state) => {
            state.current = null;
        },
        clearMembershipError: (state) => {
            state.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchMembers.pending, (state) => {
                state.status = "loading";
                state.error = null;
            })
            .addCase(fetchMembers.fulfilled, (state, action) => {
                state.status = "success";
                state.items = action.payload;
            })
            .addCase(fetchMembers.rejected, (state, action) => {
                state.status = "error";
                state.error = action.payload ?? "Failed to load members";
            })
            .addCase(fetchMember.pending, (state) => {
                state.status = "loading";
                state.error = null;
            })
            .addCase(fetchMember.fulfilled, (state, action) => {
                state.status = "success";
                state.current = action.payload;
                state.items = upsertMembership(state.items, action.payload);
            })
            .addCase(fetchMember.rejected, (state, action) => {
                state.status = "error";
                state.error = action.payload ?? "Failed to load member";
            })
            .addCase(changeMemberRoleThunk.fulfilled, (state, action) => {
                state.items = upsertMembership(state.items, action.payload);
                if (state.current?.id === action.payload.id) state.current = action.payload;
            })
            .addCase(suspendMemberThunk.fulfilled, (state, action) => {
                state.items = upsertMembership(state.items, action.payload);
                if (state.current?.id === action.payload.id) state.current = action.payload;
            })
            .addCase(reactivateMemberThunk.fulfilled, (state, action) => {
                state.items = upsertMembership(state.items, action.payload);
                if (state.current?.id === action.payload.id) state.current = action.payload;
            })
            .addCase(removeMemberThunk.fulfilled, (state, action) => {
                state.items = state.items.filter((entry) => entry.id !== action.payload);
                if (state.current?.id === action.payload) state.current = null;
            })
            .addCase(inviteMemberThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to invite member";
            })
            .addCase(changeMemberRoleThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to change role";
            })
            .addCase(suspendMemberThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to suspend member";
            })
            .addCase(reactivateMemberThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to reactivate member";
            })
            .addCase(removeMemberThunk.rejected, (state, action) => {
                state.error = action.payload ?? "Failed to remove member";
            });
    },
});

export const { clearCurrentMember, clearMembershipError } = membershipSlice.actions;
export default membershipSlice.reducer;