import { Navigate, Outlet } from "react-router-dom";
import type { RouteObject } from "react-router-dom";
import { accountsPaths, ACCOUNTS_ROUTES, PLATFORM_ROUTES } from "@/constants/routes/accounts";
import { TENANT_ROUTES } from "@/constants/routes/tenants";
import { TenantOnboardingPage } from "@/pages/tenants/TenantOnboardingPage";
import PlatformHomePage from "@/pages/accounts/PlatformHomePage";
import { TenantScopedLayout } from "@/providers/tenants";
import { useTenantSlug } from "@/hooks/tenants";
import { tenantRoutes } from "./tenants.routes";
import { accountsPrivateRoutes } from "./accounts.routes";
import { warehouseRoutes } from "./warehouse.routes";
import { catalogRoutes } from "./catalog.routes";
import { salesRoutes } from "./sales.routes";
import { suppliersRoutes } from "./suppliers.routes";
import { procurementRoutes } from "./procurement.routes";
import { inventoryRoutes } from "./inventory.routes";
import { reportingRoutes } from "./reporting.routes";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";

export const PrivateRouteGuard = () => {
    const { isAuthenticated, authScope, authInitialized, tenantSlug: authenticatedTenantSlug } = useCurrentUser();
    const tenantSlug = useTenantSlug();

    if (!authInitialized) return null;
    if (isAuthenticated && authScope === "platform") {
        return <Navigate to={PLATFORM_ROUTES.root} replace />;
    }
    if (!isAuthenticated || authScope !== "tenant" || !authenticatedTenantSlug) {
        return tenantSlug
            ? <Navigate to={accountsPaths.login(tenantSlug)} replace />
            : <Navigate to="/accounts/login" replace />;
    }
    if (tenantSlug && tenantSlug !== authenticatedTenantSlug) {
        return <Navigate to={`/t/${authenticatedTenantSlug}/dashboard`} replace />;
    }

    return <Outlet />;
};

export const PlatformPrivateRouteGuard = () => {
    const { isAuthenticated, authScope, authInitialized } = useCurrentUser();

    if (!authInitialized) return null;
    if (!isAuthenticated || authScope !== "platform") {
        return <Navigate to={PLATFORM_ROUTES.login} replace />;
    }

    return <Outlet />;
};

export const privateAppRoutes: RouteObject[] = [
    {
        path: PLATFORM_ROUTES.root,
        element: <PlatformPrivateRouteGuard />,
        children: [{ index: true, element: <PlatformHomePage /> }],
    },
    {
        path: TENANT_ROUTES.onboarding,
        element: <PrivateRouteGuard />,
        children: [{ index: true, element: <TenantOnboardingPage /> }],
    },
    {
        path: TENANT_ROUTES.root,
        element: <PrivateRouteGuard />,
        children: [{ element: <TenantScopedLayout />, children: tenantRoutes }],
    },
    {
        path: ACCOUNTS_ROUTES.root,
        element: <PrivateRouteGuard />,
        children: [{ element: <TenantScopedLayout />, children: accountsPrivateRoutes }],
    },
    {
        path: "/t/:tenantSlug",
        element: <PrivateRouteGuard />,
        children: [
            {
                element: <TenantScopedLayout />,
                children: [
                    ...warehouseRoutes,
                    ...catalogRoutes,
                    ...salesRoutes,
                    ...suppliersRoutes,
                    ...procurementRoutes,
                    ...inventoryRoutes,
                    ...reportingRoutes,
                ],
            },
        ],
    },
];