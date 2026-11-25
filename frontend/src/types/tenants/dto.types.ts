// src/types/tenants/dto.types.ts
import type { TenantRole, MembershipStatus } from "./membership.types";
import type { TenantSettings } from "./tenant.types";

/** POST /tenants/  — TenantCreateSerializer */
export interface CreateTenantDto {
    slug: string;
    name: string;
    legal_name?: string;
    contact_email?: string;
    contact_phone?: string;
    country?: string;   // serializer uppercases
    currency?: string;  // serializer uppercases
    timezone?: string;  // serializer validates IANA
}

/** PATCH /t/{slug}/  — TenantUpdateSerializer (unknown fields rejected by backend) */
export interface UpdateTenantDto {
    name?: string;
    legal_name?: string;
    contact_email?: string;
    contact_phone?: string;
    country?: string;
    currency?: string;
    timezone?: string;
}

/** POST /t/{slug}/transfer-ownership/ — TenantTransferOwnershipSerializer */
export interface TransferOwnershipDto {
    membership_id: number;
}

/** POST /t/{slug}/members/ — MembershipInviteSerializer */
export interface InviteMemberDto {
    email: string;
    role: TenantRole;
}

/** PATCH /t/{slug}/members/{id}/role/ — MembershipChangeRoleSerializer */
export interface ChangeMemberRoleDto {
    role: TenantRole;
}

/** POST /t/{slug}/invitations/revoke/ — InvitationRevokeSerializer */
export interface RevokeInvitationDto {
    invitation_id: number;
}

/** POST /t/{slug}/domains/ — DomainCreateSerializer */
export interface CreateDomainDto {
    hostname: string;
    is_primary?: boolean;
}

/** POST /t/{slug}/domains/{id}/verify/ — DomainVerifySerializer */
export interface VerifyDomainDto {
    token: string; // min 8, max 128
}

/** PATCH /t/{slug}/settings/ — SettingsUpdateSerializer */
export type UpdateSettingsDto = Partial<
    Pick<
        TenantSettings,
        | "allow_negative_stock"
        | "require_po_approval"
        | "require_stock_adjustment_reason"
        | "default_warehouse_code"
        | "po_approval_threshold"
        | "timezone"
        | "currency"
        | "locale"
    >
>;

/**
 * POST /t/{slug}/settings/reset/ — SettingsResetSerializer.
 * Omit `fields` to reset all editable settings.
 * If provided, must be a non-empty array of editable field names.
 */
export type ResetSettingsDto = {
    fields?: Array<
        | "allow_negative_stock"
        | "require_po_approval"
        | "require_stock_adjustment_reason"
        | "default_warehouse_code"
        | "po_approval_threshold"
        | "timezone"
        | "currency"
        | "locale"
    >;
};

/** POST /tenants/invitations/accept/ | decline/ */
export interface InvitationTokenDto {
    token: string; // min 16, max 128
}

/** Local alias so membership-status imports above are used, not unused. */
export type MembershipStatusFilter = MembershipStatus | "all";