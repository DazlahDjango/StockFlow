// frontend/src/types/suppliers/contact.types.ts

export type SupplierContactRole = "primary" | "sales" | "accounts" | "logistics" | "technical" | "escalation" | "other";

export interface SupplierContact {
    id: number;
    tenant_id: string;
    supplier_id: number;
    name: string;
    title: string;
    department: string;
    role: SupplierContactRole;
    email: string;
    phone: string;
    mobile: string;
    notes: string;
    is_primary: boolean;
    receives_notifications: boolean;
    metadata: Record<string, unknown>;
    created_by_id: string | null;
    updated_by_id: string | null;
    created_at: string;
    updated_at: string;
    is_deleted: boolean;
    deleted_at: string | null;
    deleted_by_id: string | null;
}

export interface SupplierContactListItem {
    id: number;
    tenant_id: string;
    supplier_id: number;
    name: string;
    title: string;
    role: SupplierContactRole;
    email: string;
    phone: string;
    mobile: string;
    is_primary: boolean;
    created_at: string;
    updated_at: string;
}

export interface SupplierContactCreatePayload {
    name: string;
    title?: string;
    department?: string;
    role?: SupplierContactRole;
    email?: string;
    phone?: string;
    mobile?: string;
    notes?: string;
    is_primary?: boolean;
    receives_notifications?: boolean;
    metadata?: Record<string, unknown>;
}

export interface SupplierContactUpdatePayload extends Partial<SupplierContactCreatePayload> { }