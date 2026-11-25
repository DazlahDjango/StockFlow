import type { RootState } from "@/store";
import type { Session } from "@/types/accounts";
import {
    selectLoading, selectSubmitting, selectError,
    selectItems, selectPagination, selectHasNextPage, selectEntity,
} from "./base.selectors";

const selectSessionState = (state: RootState) => state.accounts.sessions;

export const selectSessionList = (state: RootState) => selectItems(selectSessionState(state));
export const selectSessionPagination = (state: RootState) => selectPagination(selectSessionState(state));
export const selectSessionHasNextPage = (state: RootState) => selectHasNextPage(selectSessionState(state));
export const selectSession = (state: RootState) => selectEntity(selectSessionState(state));

export const selectSessionLoading = (state: RootState) => selectLoading(selectSessionState(state));
export const selectSessionSubmitting = (state: RootState) => selectSubmitting(selectSessionState(state));
export const selectSessionError = (state: RootState) => selectError(selectSessionState(state));

// Derived
export const selectCurrentSession = (state: RootState) =>
    selectSessionList(state).find((s) => s.is_current);

export const selectOtherActiveSessions = (state: RootState) =>
    selectSessionList(state).filter((s) => s.status === "active" && !s.is_current);

export const selectSessionById = (state: RootState, sessionId: string): Session | undefined =>
    selectSessionList(state).find((s) => s.id === sessionId);