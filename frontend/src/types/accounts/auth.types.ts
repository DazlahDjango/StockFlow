import type { User } from "./user.types";
import type { Session } from "./session.types";

export type AuthScope = "tenant" | "platform";

export interface LoginPayload {
    email: string;
    password: string;
    device_id?: string;
}

export interface LoginSuccessPayload {
    mfa_required: false;
    tokens: AuthTokens;
    session: Session;
    user: User;
}

export interface LoginMfaRequiredPayload {
    mfa_required: true;
    mfa_token: string;
}

export type LoginResponse = LoginSuccessPayload | LoginMfaRequiredPayload;

export interface AuthTokens {
    access: string;
    refresh: string;
    token_type: "Bearer";
    expires_in: number;
}

export interface MfaVerifyPayload {
    mfa_token: string;
    code: string;
    device_id?: string;
}

export interface MfaVerifyResponse {
    tokens: AuthTokens;
    session: Session;
    user: User;
}

export interface RefreshPayload {
    refresh: string;
}

export interface RefreshResponse {
    tokens: AuthTokens;
}

export interface LogoutPayload {
    all_sessions?: boolean;
}

export interface LogoutResponse {
    logged_out: boolean;
    revoked_sessions?: number;
}

export interface LockoutCheckPayload {
    email: string;
}

export interface LockoutCheckResponse {
    locked: boolean;
    failure_count: number;
    window_seconds: number;
}