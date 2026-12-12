// frontend/src/types/suppliers/note.types.ts

export type SupplierNoteVisibility = "internal" | "restricted" | "finance";

export interface SupplierNote {
    id: number;
    tenant_id: string;
    supplier_id: number;
    title: string;
    body: string;
    visibility: SupplierNoteVisibility;
    is_pinned: boolean;
    metadata: Record<string, unknown>;
    created_by_id: string | null;
    updated_by_id: string | null;
    created_at: string;
    updated_at: string;
    is_deleted: boolean;
    deleted_at: string | null;
    deleted_by_id: string | null;
}

export interface SupplierNoteListItem {
    id: number;
    tenant_id: string;
    supplier_id: number;
    title: string;
    visibility: SupplierNoteVisibility;
    is_pinned: boolean;
    created_at: string;
    updated_at: string;
}

export interface SupplierNoteCreatePayload {
    title: string;
    body: string;
    visibility?: SupplierNoteVisibility;
    is_pinned?: boolean;
    metadata?: Record<string, unknown>;
}

export interface SupplierNoteUpdatePayload extends Partial<SupplierNoteCreatePayload> { }

export interface SupplierNoteVisibilityPayload {
    visibility: SupplierNoteVisibility;
}