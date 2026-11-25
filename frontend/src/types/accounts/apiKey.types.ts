export type APIKeyStatus = "active" | "revoked" | "expired";

export type APIKeyScope = "read" | "write" | "admin";

export interface APIKey {
    id: string;
    user_id: string;
    tenant_id: string;
    name: string;
    prefix: string;
    status: APIKeyStatus;
    scopes: APIKeyScope[];
    last_used_at: string | null;
    last_used_ip: string | null;
    expires_at: string | null;
    revoked_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface APIKeyCreatePayload {
    name: string;
    scopes?: APIKeyScope[];
    expires_at?: string | null;
}

export interface APIKeyCreateResponse {
    api_key: string;
    prefix: string;
    key_id: string;
    expires_at: string | null;
    name: string;
    scopes: APIKeyScope[];
}

export interface APIKeyListParams {
    page?: number;
    page_size?: number;
    user?: string;
    tenant?: string;
    prefix?: string;
    name?: string;
    status?: APIKeyStatus[];
    scope?: APIKeyScope;
    is_usable?: boolean;
    expires_after?: string;
    expires_before?: string;
    last_used_after?: string;
    last_used_before?: string;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
    include_deleted?: boolean;
    ordering?: string;
}

export interface APIKeyRevokeResponse {
    revoked: boolean;
    key_id: string;
}