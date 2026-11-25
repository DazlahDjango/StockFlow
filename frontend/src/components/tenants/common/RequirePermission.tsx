import type { ReactNode } from "react";
import { usePermission } from "@/hooks/tenants";
import type { TenantPermission } from "@/types/tenants";

type RequirePermissionProps = {
    permission?: TenantPermission;
    anyOf?: TenantPermission[];
    allOf?: TenantPermission[];
    fallback?: ReactNode;
    children: ReactNode;
};

export const RequirePermission = ({ permission, anyOf, allOf, fallback = null, children }: RequirePermissionProps) => {
    const { can, canAny, canAll } = usePermission();
    const allowed = (() => {
        if (permission && !can(permission)) return false;
        if (anyOf && !canAny(anyOf)) return false;
        if (allOf && !canAll(allOf)) return false;
        return true;
    })();
    return <>{allowed ? children : fallback}</>;
};