// src/constants/api/tenants.ts
//
// Single source of truth for every tenants-domain endpoint.
// Mounted at: <VITE_API_BASE_URL>/tenants/...  (see backend show_urls)
// If the root urls.py ever remounts the tenants router, change ONLY API_BASE here.

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/";
export const TENANTS_API_BASE = `${API_BASE}/tenants/`;

export const tenantScopedBase = (slug: string): string =>
    `${TENANTS_API_BASE}t/${encodeURIComponent(slug)}/`;

// ---------------------------------------------------------------------------
// Global (NOT tenant-scoped) — safe to call before a tenant is resolved.
// ---------------------------------------------------------------------------
export const TENANT_ENDPOINTS = {
    /** GET list tenants for the current user | POST create tenant */
    listCreate: `${TENANTS_API_BASE}tenants/`,

    /** POST accept an invitation (body: { token }) */
    invitationAccept: `${TENANTS_API_BASE}invitations/accept/`,

    /** POST decline an invitation (body: { token }) */
    invitationDecline: `${TENANTS_API_BASE}invitations/decline/`,
} as const;

// ---------------------------------------------------------------------------
// Tenant-scoped — require a resolved slug and an active membership.
// ---------------------------------------------------------------------------
export const tenantEndpoints = (slug: string) => {
    const base = tenantScopedBase(slug);
    return {
        // Tenant lifecycle & detail
        detail: base,                                   // GET | PATCH
        activate: `${base}activate/`,                   // POST
        suspend: `${base}suspend/`,                     // POST
        archive: `${base}archive/`,                     // POST
        transferOwnership: `${base}transfer-ownership/`,// POST

        // Context (tenant, membership, permissions)
        context: `${base}context/`,                     // GET

        // Members
        members: `${base}members/`,                     // GET | POST (invite)
        member: (membershipId: number | string) =>
            `${base}members/${membershipId}/`,            // GET | DELETE
        memberRole: (membershipId: number | string) =>
            `${base}members/${membershipId}/role/`,       // PATCH
        memberSuspend: (membershipId: number | string) =>
            `${base}members/${membershipId}/suspend/`,    // POST
        memberReactivate: (membershipId: number | string) =>
            `${base}members/${membershipId}/reactivate/`, // POST

        // Invitations
        invitations: `${base}invitations/`,             // GET (pending)
        invitationRevoke: `${base}invitations/revoke/`, // POST (body: { invitation_id })

        // Domains
        domains: `${base}domains/`,                     // GET | POST
        domain: (domainId: number | string) =>
            `${base}domains/${domainId}/`,                // DELETE
        domainVerify: (domainId: number | string) =>
            `${base}domains/${domainId}/verify/`,         // POST (body: { token })

        // Settings
        settings: `${base}settings/`,                   // GET | PATCH
        settingsReset: `${base}settings/reset/`,        // POST (body: { fields? })
    } as const;
};

export type TenantEndpoints = ReturnType<typeof tenantEndpoints>;