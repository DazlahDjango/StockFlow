import type { RootState } from "@/store";
import type { Role } from "@/types/accounts";
import {
    selectLoading, selectSubmitting, selectError,
    selectItems, selectPagination, selectEntity,
} from "./base.selectors";

const selectRoleState = (state: RootState) => state.accounts.roles;

export const selectRoleList = (state: RootState) => selectItems(selectRoleState(state));
export const selectRolePagination = (state: RootState) => selectPagination(selectRoleState(state));
export const selectRoleEntity = (state: RootState) => selectEntity(selectRoleState(state));

export const selectRoleLoading = (state: RootState) => selectLoading(selectRoleState(state));
export const selectRoleSubmitting = (state: RootState) => selectSubmitting(selectRoleState(state));
export const selectRoleError = (state: RootState) => selectError(selectRoleState(state));

// Derived
export const selectRoleById = (state: RootState, roleId: string): Role | undefined =>
    selectRoleList(state).find((r) => r.id === roleId);

export const selectSystemRoles = (state: RootState) =>
    selectRoleList(state).filter((r) => r.is_system);

export const selectCustomRoles = (state: RootState) =>
    selectRoleList(state).filter((r) => !r.is_system);