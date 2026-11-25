import type { RootState } from "@/store";
import type { User } from "@/types/accounts";
import {
    selectLoading, selectSubmitting, selectError,
    selectItems, selectPagination, selectHasNextPage, selectTotalCount,
    selectEntity,
} from "./base.selectors";

const selectUserState = (state: RootState) => state.accounts.users;

// List
export const selectUserList = (state: RootState) => selectItems(selectUserState(state));
export const selectUserPagination = (state: RootState) => selectPagination(selectUserState(state));
export const selectUserHasNextPage = (state: RootState) => selectHasNextPage(selectUserState(state));
export const selectUserTotalCount = (state: RootState) => selectTotalCount(selectUserState(state));

// Single Entity (Detail View)
export const selectUser = (state: RootState) => selectEntity(selectUserState(state));
export const selectUserId = (state: RootState) => selectUserState(state).entity?.id ?? null;

// UI States
export const selectUserListLoading = (state: RootState) => selectLoading(selectUserState(state));
export const selectUserSubmitting = (state: RootState) => selectSubmitting(selectUserState(state));
export const selectUserError = (state: RootState) => selectError(selectUserState(state));

// Derived Utility Selectors
export const selectUserById = (state: RootState, userId: string): User | undefined =>
    selectUserList(state).find((u) => u.id === userId);

export const selectActiveUsers = (state: RootState) =>
    selectUserList(state).filter((u) => u.status === "active" && u.is_active);

export const selectLockedUsers = (state: RootState) =>
    selectUserList(state).filter((u) => u.status === "locked");