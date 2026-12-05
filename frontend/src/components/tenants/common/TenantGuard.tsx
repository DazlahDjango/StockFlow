import { Navigate, Outlet } from "react-router-dom";
import { useActiveTenant } from "@/contexts/tenants";
import { useTenantSlug } from "@/hooks/tenants";
import { TenantLoadingSkeleton } from "../common/TenantLoadingSkeleton";

export const TenantGuard = () => {
    const slug = useTenantSlug();
    const { status, error, isMember } = useActiveTenant();
    if (!slug) return <Navigate to="/select-tenant" replace />;
    if (status === "idle" || status === "loading") return <TenantLoadingSkeleton />;
    if (error) return <Navigate to="/select-tenant" replace state={{ error }} />;
    if (!isMember) return <Navigate to="/select-tenant" replace state={{ reason: "not-a-member" }} />;
    return <Outlet />;
};