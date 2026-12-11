// frontend/src/types/sales/note.types.ts

export type SalesNoteType = "internal" | "customer_facing" | "system" | "follow_up";
export type SalesNoteVisibility = "private" | "team" | "tenant";

export interface SalesNote {
    id: string;
    tenant_id: string;
    order_id: string | null;
    customer_id: string | null;
    note_type: SalesNoteType;
    visibility: SalesNoteVisibility;
    title: string;
    body: string;
    pinned: boolean;
    metadata: Record<string, unknown>;
    created_by_id: string | null;
    updated_by_id: string | null;
    created_at: string;
    updated_at: string;
}

export interface SalesNoteListItem {
    id: string;
    order_id: string | null;
    customer_id: string | null;
    note_type: SalesNoteType;
    visibility: SalesNoteVisibility;
    title: string;
    pinned: boolean;
    created_by_id: string | null;
    created_at: string;
    updated_at: string;
}

export interface SalesNoteCreatePayload {
    order_id?: string | null;
    customer_id?: string | null;
    note_type?: SalesNoteType;
    visibility?: SalesNoteVisibility;
    title?: string;
    body: string;
    pinned?: boolean;
    metadata?: Record<string, unknown>;
}

export interface SalesNoteUpdatePayload {
    note_type?: SalesNoteType;
    visibility?: SalesNoteVisibility;
    title?: string;
    body?: string;
    pinned?: boolean;
    metadata?: Record<string, unknown>;
}

export interface SalesNoteFilters {
    order_id?: string;
    customer_id?: string;
    note_type?: SalesNoteType[];
    visibility?: SalesNoteVisibility[];
    pinned?: boolean;
    search?: string;
    created_after?: string;
    created_before?: string;
}