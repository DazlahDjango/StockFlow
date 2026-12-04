import React from "react";
import { Navigate, Outlet } from "react-router-dom";
import type { RouteObject } from "react-router-dom";
import { MainLayout } from "@/layouts";
import { tenantRoutes } from "./tenants.routes";
import { accountsPrivateRoutes } from "./accounts.routes";
import { warehouseRoutes } from "./warehouse.routes";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";

/**
 * Guard to ensure the user is authenticated before rendering private routes.
 */
export const PrivateRouteGuard = () => {
    const { isAuthenticated } = useCurrentUser();
    // Note: If you need a loading state, add an `isLoading` to your useCurrentUser hook
    // For now, we assume isAuthenticated is synchronously resolved from Redux

    if (!isAuthenticated) {
        return <Navigate to="/accounts/login" replace />;
    }

    return <Outlet />;
};

/**
 * Exports the RouteObject array for the private app shell.
 */
export const privateAppRoutes: RouteObject[] = [
    {
        element: <PrivateRouteGuard />, // 1. Check Auth
        children: [
            {
                element: <MainLayout />, // 2. Mount the Shell (Sidebar, Topbar, Footer)
                children: [
                    // 3. Render the page content
                    ...tenantRoutes,
                    ...accountsPrivateRoutes,
                    ...warehouseRoutes,
                ],
            },
        ],
    },
];