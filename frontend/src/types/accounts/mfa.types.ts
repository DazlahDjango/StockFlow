export type MFAType = "totp" | "email" | "sms" | "backup_codes";

export type MFAStatus = "pending" | "active" | "disabled" | "revoked";

export interface MFADevice {
    id: string;
    user_id: string;
    tenant_id: string;
    mfa_type: MFAType;
    name: string;
    is_primary: boolean;
    is_active: boolean;
    is_confirmed: boolean;
    confirmed_at: string | null;
    last_used_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface MFAEnrollStartPayload {
    name?: string;
}

export interface MFAEnrollStartResponse {
    device_id: string;
    secret: string;
    provisioning_uri: string;
}

export interface MFAEnrollConfirmPayload {
    device_id: string;
    code: string;
}

export interface MFAEnrollConfirmResponse {
    device_id: string;
    backup_codes: string[];
}

export interface MFADisablePayload {
    password: string;
}

export interface MFADisableResponse {
    disabled: boolean;
    devices_deactivated: number;
}

export interface MFABackupCodesResponse {
    backup_codes: string[];
    device_id: string;
}

export interface MFADeviceRemoveResponse {
    removed: boolean;
    mfa_enabled: boolean;
}

export interface MFADeviceListParams {
    user?: string;
    tenant?: string;
    mfa_type?: MFAType[];
    is_primary?: boolean;
    is_active?: boolean;
    confirmed?: boolean;
    used_after?: string;
    used_before?: string;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
    ordering?: string;
}