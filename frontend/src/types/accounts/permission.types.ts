export interface Permission {
    id: string;
    tenant_id: string | null;
    code: string;
    name: string;
    description: string;
    resource: string;
    action: string;
    is_system: boolean;
    is_active: boolean;
    created_at: string;
    updated_at: string;
}

export interface PermissionListParams {
    page?: number;
    page_size?: number;
    search?: string;
    code?: string;
    code_contains?: string;
    name?: string;
    resource?: string;
    action?: string;
    is_system?: boolean;
    is_active?: boolean;
    tenant?: string;
    system_only?: boolean;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
    include_deleted?: boolean;
    ordering?: string;
}