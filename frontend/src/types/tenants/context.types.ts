// src/types/tenants/context.types.ts

/**
 * Action codes returned by GET /t/{slug}/context/ (ContextView.permissions).
 * These are UX-gating hints ONLY. The backend re-checks every action.
 *
 * ASSUMPTION: keys derived from the backend views' permission classes
 * (CanViewTenant, CanManageTenant, CanInviteMember, CanChangeRole,
 * CanManageMembership, CanRevokeInvitation, CanTransferOwnership).
 * Reconcile against apps/tenants/access/policies.py::_ACTION_ROLE_MATRIX.
 * Kept as a string union so unknown actions from the server are still typed as string.
 */

import type { TenantStatus } from "./tenant.types";
import type { TenantRole, MembershipStatus } from "./membership.types";

export type TenantPermission =
    | "tenant.view"
    | "tenant.manage"
    | "tenant.transfer_ownership"
    | "member.view"
    | "member.invite"
    | "member.change_role"
    | "member.suspend"
    | "member.reactivate"
    | "member.remove"
    | "invitation.view"
    | "invitation.revoke"
    | "domain.view"
    | "domain.manage"
    | "settings.view"
    | "settings.manage"
    // fallback for future actions without breaking the build:
    | (string & {});

export interface ContextTenant {
    id: number;
    slug: string;
    name: string;
    status: TenantStatus;
}

export interface ContextMembership {
    id: number;
    role: TenantRole;
    status: MembershipStatus;
}

/** GET /t/{slug}/context/ (ContextReadSerializer). */
export interface TenantContextResponse {
    tenant: ContextTenant;
    membership: ContextMembership;
    permissions: TenantPermission[];
}