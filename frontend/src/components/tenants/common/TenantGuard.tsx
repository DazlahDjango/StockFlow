import { Navigate, Outlet } from "react-router-dom";
import { useTenant } from "@/contexts/tenants";
import { useTenantBootstrap, useTenantSlug } from "@/hooks/tenants";
import { TenantLoadingSkeleton } from "../common/TenantLoadingSkeleton";

export const TenantGuard = () => {
    const slug = useTenantSlug();
    useTenantBootstrap();
    const { isReady, isLoading, error, isMember } = useTenant();
    if (!slug) return <Navigate to="/select-tenant" replace />;
    if (isLoading && !isReady) return <TenantLoadingSkeleton />;
    if (error) return <Navigate to="/select-tenant" replace state={{ error }} />;
    if (!isMember) return <Navigate to="/select-tenant" replace state={{ reason: "not-a-member" }} />;
    return <Outlet />;
};