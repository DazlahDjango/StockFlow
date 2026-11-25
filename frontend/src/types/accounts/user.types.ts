export type UserType = "platform" | "tenant" | "system";

export type UserStatus = "pending" | "active" | "inactive" | "suspended" | "locked" | "archived";

export type Gender = "male" | "female" | "other" | "undisclosed" | "";

export interface UserProfileSummary {
    id: string;
    user_id: string;
    display_name: string;
    bio: string;
    job_title: string;
    department: string;
    company_name: string;
    website: string;
    address_line_1: string;
    address_line_2: string;
    city: string;
    state: string;
    postal_code: string;
    country: string;
    secondary_phone: string;
    emergency_contact_name: string;
    emergency_contact_phone: string;
    avatar_url: string;
    created_at: string;
    updated_at: string;
}

export interface User {
    id: string;
    email: string;
    username: string;
    first_name: string;
    last_name: string;
    display_name: string;
    phone_number: string;
    gender: Gender;
    date_of_birth: string | null;
    avatar: string | null;
    user_type: UserType;
    status: UserStatus;
    is_active: boolean;
    is_staff: boolean;
    is_email_verified: boolean;
    is_phone_verified: boolean;
    is_mfa_enabled: boolean;
    email_verified_at: string | null;
    last_login_at: string | null;
    last_activity_at: string | null;
    timezone: string;
    locale: string;
    created_at: string;
    updated_at: string;
    profile: UserProfileSummary | null;
    permissions: string[];
}

export interface UserCreatePayload {
    email: string;
    username: string;
    password: string;
    first_name?: string;
    last_name?: string;
    phone_number?: string;
    user_type?: UserType;
}

export interface UserCreateResponse {
    user: User;
    requires_email_verification: boolean;
}

export interface UserUpdatePayload {
    first_name?: string;
    last_name?: string;
    phone_number?: string;
    gender?: Gender;
    date_of_birth?: string | null;
    timezone?: string;
    locale?: string;
    status?: UserStatus;
    is_active?: boolean;
    is_email_verified?: boolean;
}

export interface UserListParams {
    page?: number;
    page_size?: number;
    search?: string;
    email?: string;
    email_contains?: string;
    username?: string;
    username_contains?: string;
    first_name?: string;
    last_name?: string;
    phone_number?: string;
    status?: UserStatus[];
    user_type?: UserType[];
    gender?: Gender;
    is_active?: boolean;
    is_email_verified?: boolean;
    is_phone_verified?: boolean;
    is_mfa_enabled?: boolean;
    is_staff?: boolean;
    is_superuser?: boolean;
    is_locked?: boolean;
    tenant?: string;
    has_profile?: boolean;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
    include_deleted?: boolean;
    ordering?: string;
}

export interface UserActivateResponse {
    id: string;
    status: UserStatus;
    is_active: boolean;
}

export interface UserDeactivateResponse {
    id: string;
    status: UserStatus;
    is_active: boolean;
}