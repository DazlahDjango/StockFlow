export type SupplierOrderReferenceStatus = "active" | "fulfilled" | "cancelled";

export interface SupplierOrderReference {
    id: string;
    purchase_order: string;
    supplier: string;
    reference: string;
    status: SupplierOrderReferenceStatus;
    notes: string;
    metadata: Record<string, unknown> | null;
    created_at: string;
    updated_at: string;
}

export interface SupplierOrderReferenceInput {
    purchase_order: string;
    supplier: string;
    reference: string;
    status?: SupplierOrderReferenceStatus;
    notes?: string;
    metadata?: Record<string, unknown> | null;
}

export interface SupplierOrderReferenceUpdateInput {
    reference?: string;
    status?: SupplierOrderReferenceStatus;
    notes?: string;
    metadata?: Record<string, unknown> | null;
}

export interface SupplierOrderReferenceFilters {
    status?: SupplierOrderReferenceStatus | SupplierOrderReferenceStatus[];
    purchase_order?: string;
    supplier?: string;
    reference?: string;
    search?: string;
    created_after?: string;
    created_before?: string;
    page?: number;
    page_size?: number;
}