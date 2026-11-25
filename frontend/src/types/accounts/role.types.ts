import type { Permission } from "./permission.types";
import type { UserType } from "./user.types";

export interface Role {
    id: string;
    tenant_id: string;
    code: string;
    name: string;
    description: string;
    user_type: UserType;
    is_system: boolean;
    is_default: boolean;
    is_active: boolean;
    permissions: Permission[];
    created_at: string;
    updated_at: string;
}

export interface RoleCreatePayload {
    code: string;
    name: string;
    description?: string;
    user_type?: UserType;
    is_default?: boolean;
    is_active?: boolean;
    permission_codes?: string[];
}

export interface RoleUpdatePayload {
    code?: string;
    name?: string;
    description?: string;
    user_type?: UserType;
    is_default?: boolean;
    is_active?: boolean;
    permission_codes?: string[];
}

export interface RoleListParams {
    page?: number;
    page_size?: number;
    search?: string;
    code?: string;
    code_contains?: string;
    name?: string;
    user_type?: UserType[];
    is_system?: boolean;
    is_default?: boolean;
    is_active?: boolean;
    tenant?: string;
    has_permission?: string;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
    include_deleted?: boolean;
    ordering?: string;
}