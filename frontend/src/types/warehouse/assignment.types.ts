export type AssignmentRole = "manager" | "supervisor" | "operator" | "receiver" | "picker" | "packer" | "dispatcher" | "counter" | "auditor" | "viewer";
export type AssignmentStatus = "active" | "suspended" | "revoked";

export interface Assignment {
    id: number;
    tenant_id: string;
    warehouse_id: number;
    user_id: number;
    user_email: string;
    user_name: string | null;
    role: AssignmentRole;
    status: AssignmentStatus;
    is_primary: boolean;
    notes: string;
    assigned_at: string | null;
    revoked_at: string | null;
    created_at: string;
    updated_at: string;
    created_by: number | null;
    updated_by: number | null;
}

export interface AssignmentCreatePayload {
    user: number;
    role?: AssignmentRole;
    is_primary?: boolean;
    notes?: string;
}

export interface AssignmentBulkAssignPayload {
    users: number[];
    role?: AssignmentRole;
    notes?: string;
}

export interface AssignmentUpdateRolePayload {
    role: AssignmentRole;
}