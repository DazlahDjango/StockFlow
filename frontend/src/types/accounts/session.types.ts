export type SessionStatus = "active" | "expired" | "revoked" | "logged_out";

export type SessionRevokeReason =
    | "user_logout"
    | "user_revoked"
    | "password_changed"
    | "mfa_changed"
    | "admin_revoked"
    | "security_event"
    | "expired"
    | "";

export interface Session {
    id: string;
    user_id: string;
    tenant_id: string;
    status: SessionStatus;
    revoke_reason: SessionRevokeReason;
    device_id: string;
    device_name: string;
    device_type: string;
    user_agent: string;
    ip_address: string | null;
    location: string;
    issued_at: string;
    last_activity_at: string;
    expires_at: string;
    revoked_at: string | null;
    logged_out_at: string | null;
    is_current: boolean;
    created_at: string;
    updated_at: string;
}

export interface SessionListParams {
    user?: string;
    tenant?: string;
    status?: SessionStatus[];
    revoke_reason?: SessionRevokeReason[];
    device_id?: string;
    device_type?: string;
    ip_address?: string;
    is_active?: boolean;
    expires_after?: string;
    expires_before?: string;
    issued_after?: string;
    issued_before?: string;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
    include_deleted?: boolean;
    ordering?: string;
    cursor?: string;
    page_size?: number;
}

export interface SessionRevokeResponse {
    revoked: boolean;
    session_id: string;
}

export interface SessionRevokeAllPayload {
    exclude_current?: boolean;
}

export interface SessionRevokeAllResponse {
    revoked: number;
}