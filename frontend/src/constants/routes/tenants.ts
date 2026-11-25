export const TENANT_ROUTES = {
    onboarding: "/tenants/new",
    selectTenant: "/select-tenant",
    acceptInvitation: "/invitations/accept",
    root: "/t/:slug",
    dashboard: "dashboard",
    members: "members",
    invitations: "invitations",
    domains: "domains",
    settings: "settings",
} as const;

export const tenantPaths = {
    onboarding: () => TENANT_ROUTES.onboarding,
    selectTenant: () => TENANT_ROUTES.selectTenant,
    acceptInvitation: (token?: string) => token ? `${TENANT_ROUTES.acceptInvitation}?token=${encodeURIComponent(token)}` : TENANT_ROUTES.acceptInvitation,
    root: (slug: string) => `/t/${encodeURIComponent(slug)}`,
    dashboard: (slug: string) => `/t/${encodeURIComponent(slug)}/dashboard`,
    members: (slug: string) => `/t/${encodeURIComponent(slug)}/members`,
    invitations: (slug: string) => `/t/${encodeURIComponent(slug)}/invitations`,
    domains: (slug: string) => `/t/${encodeURIComponent(slug)}/domains`,
    settings: (slug: string) => `/t/${encodeURIComponent(slug)}/settings`,
} as const;