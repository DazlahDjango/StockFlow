export interface UserProfile {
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

export interface UserProfileUpdatePayload {
    display_name?: string;
    bio?: string;
    job_title?: string;
    department?: string;
    company_name?: string;
    website?: string;
    address_line_1?: string;
    address_line_2?: string;
    city?: string;
    state?: string;
    postal_code?: string;
    country?: string;
    secondary_phone?: string;
    emergency_contact_name?: string;
    emergency_contact_phone?: string;
}

export interface AvatarUploadResponse {
    avatar_url: string;
    thumbnail_url: string;
    width: number;
    height: number;
    size_bytes: number;
}

export interface AvatarRemoveResponse {
    removed: boolean;
}