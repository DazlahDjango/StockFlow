// src/types/tenants/membership.types.ts

/**
 * Role codes used by TenantMembership.role.
 * ASSUMPTION: derived from the architecture doc's role table + UserRole.choices.
 * Confirm against apps/common/constants.py::UserRole — one-line change if different.
 */
export type TenantRole =
    | "owner"
    | "admin"
    | "operations_manager"
    | "inventory_controller"
    | "warehouse_manager"
    | "warehouse_staff"
    | "procurement_officer"
    | "sales_representative"
    | "finance"
    | "auditor";

export type MembershipStatus = "active" | "invited" | "suspended" | "removed";

/** GET /t/{slug}/members/ item (MembershipReadSerializer). */
export interface TenantMembership {
    id: number;
    user: number;                 // user id
    user_email: string;
    user_full_name: string;
    role: TenantRole;
    status: MembershipStatus;
    is_active: boolean;
    invited_at: string | null;
    accepted_at: string | null;
    suspended_at: string | null;
    removed_at: string | null;
    created_at: string;
}

export type InvitationStatus =
    | "pending"
    | "accepted"
    | "declined"
    | "revoked"
    | "expired";

/** GET /t/{slug}/invitations/ item (InvitationReadSerializer). */
export interface TenantInvitation {
    id: number;
    email: string;
    role: TenantRole;
    status: InvitationStatus;
    invited_by: number | null;
    invited_by_email: string | null;
    accepted_by: number | null;
    accepted_by_email: string | null;
    expires_at: string;
    accepted_at: string | null;
    declined_at: string | null;
    revoked_at: string | null;
    expired_at: string | null;
    created_at: string;
    /**
     * ⚠️ Present ONLY on the POST invite response (MembershipListView.post),
     * so the inviter can copy the token/link. Never on list reads.
     * Display once, never persist or log.
     */
    token?: string;
}