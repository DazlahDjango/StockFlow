import { Navigate, type RouteObject } from "react-router-dom";
import { TenantGuard } from "@/components/tenants/common/TenantGuard";
import { TENANT_ROUTES } from "@/constants/routes/tenants";
import { TenantOverviewPage } from "@/pages/tenants/TenantOverviewPage";
import { TenantMembersPage } from "@/pages/tenants/TenantMembersPage";
import { TenantInvitationsPage } from "@/pages/tenants/TenantInvitationsPage";
import { TenantDomainsPage } from "@/pages/tenants/TenantDomainsPage";
import { TenantSettingsPage } from "@/pages/tenants/TenantSettingsPage";
import { TenantOnboardingPage } from "@/pages/tenants/TenantOnboardingPage";

export const tenantRoutes: RouteObject[] = [
    // Onboarding is outside the main dashboard shell
    {
        path: TENANT_ROUTES.onboarding,
        element: <TenantOnboardingPage />,
    },
    // Main Tenant Dashboard Routes
    {
        path: TENANT_ROUTES.root, // /t/:slug
        children: [
            {
                element: <TenantGuard />, // Ensures tenant is loaded and user has membership
                children: [
                    { index: true, element: <Navigate to={TENANT_ROUTES.dashboard} replace /> },
                    { path: TENANT_ROUTES.dashboard, element: <TenantOverviewPage /> },
                    { path: TENANT_ROUTES.members, element: <TenantMembersPage /> },
                    { path: TENANT_ROUTES.invitations, element: <TenantInvitationsPage /> },
                    { path: TENANT_ROUTES.domains, element: <TenantDomainsPage /> },
                    { path: TENANT_ROUTES.settings, element: <TenantSettingsPage /> },
                ],
            },
        ],
    },
];