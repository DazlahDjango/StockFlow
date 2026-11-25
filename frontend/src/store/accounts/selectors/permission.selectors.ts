import type { RootState } from "@/store";
import type { Permission } from "@/types/accounts";
import {
    selectLoading, selectSubmitting, selectError,
    selectItems, selectPagination, selectEntity,
} from "./base.selectors";

const selectPermState = (state: RootState) => state.accounts.permissions;

export const selectPermissionList = (state: RootState) => selectItems(selectPermState(state));
export const selectPermissionPagination = (state: RootState) => selectPagination(selectPermState(state));
export const selectPermissionEntity = (state: RootState) => selectEntity(selectPermState(state));

export const selectPermissionLoading = (state: RootState) => selectLoading(selectPermState(state));
export const selectPermissionSubmitting = (state: RootState) => selectSubmitting(selectPermState(state));
export const selectPermissionError = (state: RootState) => selectError(selectPermState(state));

// Derived
export const selectPermissionsByResource = (state: RootState) => {
    const perms = selectPermissionList(state);
    return perms.reduce<Record<string, Permission[]>>((acc, perm) => {
        if (!acc[perm.resource]) acc[perm.resource] = [];
        acc[perm.resource]!.push(perm);
        return acc;
    }, {});
};

export const selectSystemPermissions = (state: RootState) =>
    selectPermissionList(state).filter((p) => p.is_system);