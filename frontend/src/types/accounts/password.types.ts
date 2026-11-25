export interface PasswordChangePayload {
    current_password: string;
    new_password: string;
    confirm_password: string;
}

export interface PasswordChangeResponse {
    changed: boolean;
}

export interface PasswordResetRequestPayload {
    email: string;
}

export interface PasswordResetRequestResponse {
    requested: boolean;
}

export interface PasswordResetConfirmPayload {
    token: string;
    new_password: string;
    confirm_password: string;
}

export interface PasswordResetConfirmResponse {
    reset: boolean;
    user_id: string;
}

export interface AdminPasswordResetPayload {
    new_password: string;
}

export interface AdminPasswordResetResponse {
    changed: boolean;
}