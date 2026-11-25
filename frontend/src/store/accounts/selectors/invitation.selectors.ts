import type { RootState } from "@/store";
import type { Invitation } from "@/types/accounts";
import {
    selectLoading, selectSubmitting, selectError,
    selectItems, selectPagination,
} from "./base.selectors";

const selectInvitationState = (state: RootState) => state.accounts.invitations;

export const selectInvitationList = (state: RootState) => selectItems(selectInvitationState(state));
export const selectInvitationPagination = (state: RootState) => selectPagination(selectInvitationState(state));

export const selectInvitationLoading = (state: RootState) => selectLoading(selectInvitationState(state));
export const selectInvitationSubmitting = (state: RootState) => selectSubmitting(selectInvitationState(state));
export const selectInvitationError = (state: RootState) => selectError(selectInvitationState(state));

// Derived
export const selectPendingInvitations = (state: RootState) =>
    selectInvitationList(state).filter((i) => i.status === "pending");

export const selectInvitationByEmail = (state: RootState, email: string): Invitation | undefined =>
    selectInvitationList(state).find((i) => i.email.toLowerCase() === email.toLowerCase());