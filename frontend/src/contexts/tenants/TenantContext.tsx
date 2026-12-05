import { createContext, useContext } from "react";
import type { ContextMembership, ContextTenant, TenantContextResponse, TenantPermission, TenantRole } from "@/types/tenants";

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
    status: "idle" | "loading" | "success" | "error";
    error: string | null;
    can: (permission: TenantPermission) => boolean;
    canAny: (permissions: TenantPermission[]) => boolean;
    canAll: (permissions: TenantPermission[]) => boolean;
};

export const TenantContext = createContext<TenantContextValue | null>(null);

export const useActiveTenant = (): TenantContextValue => {
    const value = useContext(TenantContext);
    if (!value) {
        throw new Error("useActiveTenant must be used within TenantProvider");
    }
    return value;
};

export const useOptionalTenant = (): TenantContextValue | null => useContext(TenantContext);
