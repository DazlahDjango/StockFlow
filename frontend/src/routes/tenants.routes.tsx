import { lazy } from "react";
import { Navigate, type RouteObject } from "react-router-dom";
import { TenantGuard } from "@/components/tenants/common/TenantGuard";
import { TENANT_ROUTES } from "@/constants/routes/tenants";

const TenantOverviewPage = lazy(() => import("@/pages/tenants/TenantOverviewPage").then(m => ({ default: m.TenantOverviewPage })));
const TenantMembersPage = lazy(() => import("@/pages/tenants/TenantMembersPage").then(m => ({ default: m.TenantMembersPage })));
const TenantInvitationsPage = lazy(() => import("@/pages/tenants/TenantInvitationsPage").then(m => ({ default: m.TenantInvitationsPage })));
const TenantDomainsPage = lazy(() => import("@/pages/tenants/TenantDomainsPage").then(m => ({ default: m.TenantDomainsPage })));
const TenantSettingsPage = lazy(() => import("@/pages/tenants/TenantSettingsPage").then(m => ({ default: m.TenantSettingsPage })));

export const tenantRoutes: RouteObject[] = [
    {
        element: <TenantGuard />,
        children: [
            { index: true, element: <Navigate to={TENANT_ROUTES.dashboard} replace /> },
            { path: TENANT_ROUTES.dashboard, element: <TenantOverviewPage /> },
            { path: TENANT_ROUTES.members, element: <TenantMembersPage /> },
            { path: TENANT_ROUTES.invitations, element: <TenantInvitationsPage /> },
            { path: TENANT_ROUTES.domains, element: <TenantDomainsPage /> },
            { path: TENANT_ROUTES.settings, element: <TenantSettingsPage /> },
        ],
    },
];