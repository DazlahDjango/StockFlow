import React, { createContext, useCallback, useContext, useMemo, type ReactNode } from "react";
import { useTenantContext, useTenantSlug } from "@/hooks/tenants";
import type {
    ContextMembership,
    ContextTenant,
    TenantContextResponse,
    TenantPermission,
    TenantRole
} from "@/types/tenants";

export type TenantContextValue = {
    slug: string | null;
    context: TenantContextResponse | null;
    tenant: ContextTenant | null;
    membership: ContextMembership | null;
    role: TenantRole | null;
    permissions: TenantPermission[];
    isOwner: boolean;
    isAdmin: boolean;
    isMember: boolean;
    isLoading: boolean;
    isReady: boolean;
    error: string | null;
    can: (permission: TenantPermission) => boolean;
    canAny: (permissions: TenantPermission[]) => boolean;
    canAll: (permissions: TenantPermission[]) => boolean;
};

const TenantContext = createContext<TenantContextValue | null>(null);

export const TenantProvider = ({ children }: { children: ReactNode }) => {
    const slug = useTenantSlug();
    const { data, flags, checks, status, error, isLoading } = useTenantContext();

    const isReady = useMemo(() => status === "success" && data.membership !== null, [status, data.membership]);
    const isMember = useMemo(() => data.membership?.status === "active", [data.membership]);

    const can = useCallback((permission: TenantPermission) => checks.hasPermission(permission), [checks]);
    const canAny = useCallback((list: TenantPermission[]) => checks.hasAnyPermission(list), [checks]);
    const canAll = useCallback((list: TenantPermission[]) => checks.hasAllPermissions(list), [checks]);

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
            error,
            can,
            canAny,
            canAll,
        }),
        [slug, data, flags, isMember, isLoading, isReady, error, can, canAny, canAll],
    );

    return <TenantContext.Provider value={value}>{children}</TenantContext.Provider>;
};

export const useActiveTenant = (): TenantContextValue => {
    const value = useContext(TenantContext);
    if (!value) throw new Error("useActiveTenant must be used within TenantProvider");
    return value;
};

export const useOptionalTenant = (): TenantContextValue | null => useContext(TenantContext);