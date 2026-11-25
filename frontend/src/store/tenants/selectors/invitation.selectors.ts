import type { RootState } from "../../store";
import type { InvitationStatus, TenantInvitation } from "../../../types/tenants";

export const selectInvitationState = (state: RootState) => state.tenants.invitation;

export const selectInvitationItems = (state: RootState): TenantInvitation[] => selectInvitationState(state).items;

export const selectInvitationStatus = (state: RootState) => selectInvitationState(state).status;

export const selectInvitationError = (state: RootState): string | null => selectInvitationState(state).error;

export const selectInvitationIsLoading = (state: RootState): boolean => selectInvitationState(state).status === "loading";

export const selectInvitationById = (state: RootState, invitationId: number): TenantInvitation | undefined =>
    selectInvitationItems(state).find((invitation) => invitation.id === invitationId);

export const selectInvitationsByStatus = (state: RootState, status: InvitationStatus): TenantInvitation[] =>
    selectInvitationItems(state).filter((invitation) => invitation.status === status);

export const selectPendingInvitations = (state: RootState): TenantInvitation[] => selectInvitationsByStatus(state, "pending");

export const selectInvitationCount = (state: RootState): number => selectInvitationItems(state).length;