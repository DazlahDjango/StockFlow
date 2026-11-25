import { useCallback } from "react";
import { useAppSelector } from "@/store/hooks";
import { selectCurrentRole, selectIsAdmin, selectIsOwner, selectPermissions } from "@/store/tenants/selectors";
import type { TenantPermission, TenantRole } from "@/types/tenants";

export const usePermission = () => {
    const role = useAppSelector(selectCurrentRole);
    const permissions = useAppSelector(selectPermissions);
    const isOwner = useAppSelector(selectIsOwner);
    const isAdmin = useAppSelector(selectIsAdmin);
    const can = useCallback((permission: TenantPermission) => permissions.includes(permission), [permissions]);
    const canAny = useCallback((list: TenantPermission[]) => list.some((permission) => permissions.includes(permission)), [permissions]);
    const canAll = useCallback((list: TenantPermission[]) => list.every((permission) => permissions.includes(permission)), [permissions]);
    const hasRole = useCallback((target: TenantRole) => role === target, [role]);
    const hasAnyRole = useCallback((list: TenantRole[]) => (role ? list.includes(role) : false), [role]);

    return { role, permissions, isOwner, isAdmin, can, canAny, canAll, hasRole, hasAnyRole };
};