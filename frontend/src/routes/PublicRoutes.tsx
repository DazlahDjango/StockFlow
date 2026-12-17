import { lazy } from "react";
import { Navigate, Outlet, type RouteObject } from "react-router-dom";
import { AuthLayout } from "@/layouts";
import { accountsPublicRoutes } from "./accounts.routes";
import { ACCOUNTS_ROUTES, PLATFORM_ROUTES } from "@/constants/routes/accounts";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";
import { useTenantSlug } from "@/hooks/tenants";
import PlatformLoginPage from "@/pages/accounts/PlatformLoginPage";

const LoginPage = lazy(() => import("@/pages/accounts/LoginPage"));

export const PublicOnlyRouteGuard = () => {
    const { isAuthenticated, authScope, authInitialized, tenantSlug: authenticatedTenantSlug } = useCurrentUser();
    const routeTenantSlug = useTenantSlug();

    if (!authInitialized) return null;
    if (isAuthenticated) {
        if (authScope === "platform") {
            return <Navigate to={PLATFORM_ROUTES.root} replace />;
        }
        if (authenticatedTenantSlug) {
            return <Navigate to={`/t/${authenticatedTenantSlug}/dashboard`} replace />;
        }
        if (routeTenantSlug) {
            return <Navigate to={`/t/${routeTenantSlug}/dashboard`} replace />;
        }
        return <Navigate to="/accounts/login" replace />;
    }

    return <Outlet />;
};

export const PlatformPublicRouteGuard = () => {
    const { isAuthenticated, authScope, authInitialized, tenantSlug } = useCurrentUser();

    if (!authInitialized) return null;
    if (isAuthenticated) {
        return (
            <Navigate
                to={authScope === "platform"
                    ? PLATFORM_ROUTES.root
                    : tenantSlug
                        ? `/t/${tenantSlug}/dashboard`
                        : "/accounts/login"}
                replace
            />
        );
    }

    return <Outlet />;
};

export const publicAppRoutes: RouteObject[] = [
    { path: "/accounts/login", element: <LoginPage /> },
    { path: "/accounts/register", element: <Navigate to="/accounts/login" replace /> },
    {
        path: ACCOUNTS_ROUTES.root,
        element: <PublicOnlyRouteGuard />,
        children: [
            {
                element: <AuthLayout />,
                children: accountsPublicRoutes,
            },
        ],
    },
    {
        path: PLATFORM_ROUTES.root,
        element: <PlatformPublicRouteGuard />,
        children: [
            {
                path: "login",
                element: <AuthLayout />,
                children: [{ index: true, element: <PlatformLoginPage /> }],
            },
        ],
    },
];