// frontend/src/types/suppliers/document.types.ts

export type SupplierDocumentType = "contract" | "tax_certificate" | "registration" | "insurance" | "compliance" | "bank_letter" | "price_list" | "other";

export type SupplierDocumentStatus = "pending" | "approved" | "rejected" | "expired";

export interface SupplierDocument {
    id: number;
    tenant_id: string;
    supplier_id: number;
    document_type: SupplierDocumentType;
    status: SupplierDocumentStatus;
    title: string;
    description: string;
    file: string;
    file_name: string;
    file_extension: string;
    mime_type: string;
    size_bytes: number;
    checksum: string;
    version: number;
    replaces_id: number | null;
    expires_at: string | null;
    is_verified: boolean;
    verified_at: string | null;
    verified_by_id: string | null;
    rejection_reason: string;
    metadata: Record<string, unknown>;
    created_by_id: string | null;
    updated_by_id: string | null;
    created_at: string;
    updated_at: string;
    is_deleted: boolean;
    deleted_at: string | null;
    deleted_by_id: string | null;
}

export interface SupplierDocumentListItem {
    id: number;
    tenant_id: string;
    supplier_id: number;
    document_type: SupplierDocumentType;
    status: SupplierDocumentStatus;
    title: string;
    file_name: string;
    file_extension: string;
    size_bytes: number;
    is_verified: boolean;
    expires_at: string | null;
    version: number;
    created_at: string;
    updated_at: string;
}

export interface SupplierDocumentCreatePayload {
    document_type?: SupplierDocumentType;
    title: string;
    description?: string;
    file: File;
    file_name?: string;
    expires_at?: string | null;
    metadata?: Record<string, unknown>;
}

export interface SupplierDocumentUpdatePayload {
    document_type?: SupplierDocumentType;
    title?: string;
    description?: string;
    expires_at?: string | null;
    metadata?: Record<string, unknown>;
}

export interface SupplierDocumentReplacePayload {
    file: File;
    title?: string;
    document_type?: SupplierDocumentType;
    description?: string;
    expires_at?: string | null;
}

export interface SupplierDocumentRejectPayload {
    reason: string;
}

export interface SupplierDocumentDownloadResponse {
    url: string;
}