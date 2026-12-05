import type { RootState } from "../../types";
import type { TenantContextResponse, TenantPermission, TenantRole } from "../../../types/tenants";

export const selectContextState = (state: RootState) => state.tenants.context;

export const selectTenantContext = (state: RootState): TenantContextResponse | null => selectContextState(state).current;

export const selectContextStatus = (state: RootState) => selectContextState(state).status;

export const selectContextError = (state: RootState): string | null => selectContextState(state).error;

export const selectContextIsLoading = (state: RootState): boolean => selectContextState(state).status === "loading";

export const selectContextTenant = (state: RootState) => selectTenantContext(state)?.tenant ?? null;

export const selectContextMembership = (state: RootState) => selectTenantContext(state)?.membership ?? null;

export const selectCurrentRole = (state: RootState): TenantRole | null => selectContextMembership(state)?.role ?? null;

export const selectPermissions = (state: RootState): TenantPermission[] => selectTenantContext(state)?.permissions ?? [];

export const selectHasPermission = (state: RootState, permission: TenantPermission): boolean =>
    selectPermissions(state).includes(permission);

export const selectHasAnyPermission = (state: RootState, permissions: TenantPermission[]): boolean =>
    permissions.some((permission) => selectHasPermission(state, permission));

export const selectHasAllPermissions = (state: RootState, permissions: TenantPermission[]): boolean =>
    permissions.every((permission) => selectHasPermission(state, permission));

export const selectIsOwner = (state: RootState): boolean => selectCurrentRole(state) === "owner";

export const selectIsAdmin = (state: RootState): boolean => {
    const role = selectCurrentRole(state);
    return role === "owner" || role === "admin";
};