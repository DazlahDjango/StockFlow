import { useCallback, useMemo, type ReactNode } from "react";
import { useTenantContext, useTenantBootstrap, useTenantSlug } from "@/hooks/tenants";
import { TenantContext } from "@/contexts/tenants/TenantContext";
import type { TenantContextValue } from "@/contexts/tenants";
import type { TenantPermission } from "@/types/tenants";

interface TenantProviderProps {
    children: ReactNode;
}

export const TenantProvider = ({ children }: TenantProviderProps) => {
    const slug = useTenantSlug();
    useTenantBootstrap();
    const { data, flags, status, error, isLoading } = useTenantContext();
    const isReady = status === "success" && data.membership !== null;
    const isMember = data.membership?.status === "active";
    const permissions = data.permissions;
    const can = useCallback((permission: TenantPermission) => permissions.includes(permission), [permissions]);
    const canAny = useCallback((list: TenantPermission[]) => list.some((permission) => permissions.includes(permission)), [permissions]);
    const canAll = useCallback((list: TenantPermission[]) => list.every((permission) => permissions.includes(permission)), [permissions]);

    const value = useMemo<TenantContextValue>(
        () => ({
            slug,
            context: data.context,
            tenant: data.tenant,
            membership: data.membership,
            role: data.role,
            permissions: data.permissions,
            isOwner: flags.isOwner,
            isAdmin: flags.isAdmin,
            isMember,
            isLoading,
            isReady,
            status,
            error,
            can,
            canAny,
            canAll,
        }),
        [
            slug,
            data.context,
            data.tenant,
            data.membership,
            data.role,
            permissions,
            flags.isOwner,
            flags.isAdmin,
            isMember,
            isLoading,
            isReady,
            status,
            error,
            can,
            canAny,
            canAll,
        ],
    );

    return <TenantContext.Provider value={value}>{children}</TenantContext.Provider>;
};
