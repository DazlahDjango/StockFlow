// frontend/src/types/suppliers/quota.types.ts

export type SupplierQuotaKey =
    | "max_suppliers"
    | "max_contacts_per_supplier"
    | "max_addresses_per_supplier"
    | "max_documents_per_supplier"
    | "max_bank_accounts_per_supplier"
    | "max_categories"
    | "max_notes_per_supplier"
    | "max_storage_mb";

export interface SupplierQuota {
    id: number;
    tenant_id: string;
    key: SupplierQuotaKey;
    limit: number;
    used: number;
    remaining: number | null;
    is_exceeded: boolean;
    description: string;
    created_at: string;
    updated_at: string;
}

export interface SupplierQuotaDetailResponse {
    key: SupplierQuotaKey;
    limit: number;
    used: number;
    remaining: number | null;
    is_exceeded: boolean;
}

export interface SupplierQuotaSnapshotEntry {
    key: SupplierQuotaKey;
    limit: number;
    used: number;
    remaining: number | null;
    is_exceeded: boolean;
}

export interface SupplierQuotaUpdatePayload {
    limit?: number;
    used?: number;
}

export interface SupplierQuotaCapacityResponse {
    key: SupplierQuotaKey;
    increment: number;
    has_capacity: boolean;
}