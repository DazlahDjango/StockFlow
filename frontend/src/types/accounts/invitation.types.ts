export type InvitationStatus = "pending" | "verified" | "expired" | "revoked";

export interface Invitation {
    id: string;
    email: string;
    role_id: string | null;
    status: InvitationStatus;
    invited_by: string | null;
    expires_at: string;
    accepted_at: string | null;
    created_at: string;
}

export interface InvitationSendPayload {
    email: string;
    role_id?: string | null;
}

export interface InvitationAcceptPayload {
    token: string;
    email: string;
}

export interface InvitationAcceptResponse {
    accepted: boolean;
    tenant_id: string;
}

export interface InvitationRevokeResponse {
    revoked: boolean;
    invitation_id: string;
}