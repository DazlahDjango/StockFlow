export type VerificationStatus = "pending" | "verified" | "expired" | "revoked";

export interface EmailVerification {
    id: string;
    user_id: string;
    email: string;
    status: VerificationStatus;
    attempts: number;
    expires_at: string;
    verified_at: string | null;
    created_at: string;
}

export interface EmailVerificationConfirmPayload {
    token: string;
}

export interface EmailVerificationConfirmResponse {
    verified: boolean;
    user_id: string;
}

export interface EmailVerificationResendPayload {
    email: string;
}

export interface EmailVerificationResendResponse {
    sent: boolean;
}