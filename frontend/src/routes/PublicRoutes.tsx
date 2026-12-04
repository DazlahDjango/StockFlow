import React from "react";
import { Navigate, Outlet } from "react-router-dom";
import type { RouteObject } from "react-router-dom";
import { AuthLayout } from "@/layouts";
import { accountsPublicRoutes } from "./accounts.routes";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";

export const PublicOnlyRouteGuard = () => {
    const { isAuthenticated } = useCurrentUser();

    if (isAuthenticated) {
        // If they are logged in, redirect them away from Login/Register
        return <Navigate to="/t/default/dashboard" replace />;
    }

    return <Outlet />;
};

export const publicAppRoutes: RouteObject[] = [
    {
        element: <PublicOnlyRouteGuard />,
        children: [
            {
                element: <AuthLayout />,
                children: [
                    ...accountsPublicRoutes,
                ],
            },
        ],
    },
];