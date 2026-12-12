import type { PurchaseRequestLine, PurchaseRequestLineInput } from "./purchaseRequestLine.types";

export type PurchaseRequestStatus = "draft" | "submitted" | "approved" | "rejected" | "cancelled" | "converted" | "closed";

export interface PurchaseRequest {
    id: string;
    reference: string;
    title: string;
    status: PurchaseRequestStatus;
    requested_by: string | null;
    warehouse: string | null;
    preferred_supplier: string | null;
    currency: string;
    notes: string;
    external_reference: string;
    submitted_at: string | null;
    decided_at: string | null;
    cancelled_at: string | null;
    converted_at: string | null;
    closed_at: string | null;
    converted_order: string | null;
    lines: PurchaseRequestLine[];
    created_at: string;
    updated_at: string;
}

export interface PurchaseRequestListItem {
    id: string;
    reference: string;
    title: string;
    status: PurchaseRequestStatus;
    warehouse: string | null;
    preferred_supplier: string | null;
    currency: string;
    line_count: number;
    total_quantity: string;
    estimated_total: string;
    pending_approval_count: number;
    approved_approval_count: number;
    rejected_approval_count: number;
    created_at: string;
    updated_at: string;
}

export interface PurchaseRequestInput {
    reference?: string;
    title: string;
    warehouse?: string | null;
    preferred_supplier?: string | null;
    currency?: string;
    notes?: string;
    external_reference?: string;
    lines?: PurchaseRequestLineInput[];
}

export interface PurchaseRequestUpdateInput {
    title?: string;
    warehouse?: string | null;
    preferred_supplier?: string | null;
    currency?: string;
    notes?: string;
    external_reference?: string;
    lines?: PurchaseRequestLineInput[];
}

export interface PurchaseRequestFilters {
    status?: PurchaseRequestStatus | PurchaseRequestStatus[];
    warehouse?: string;
    preferred_supplier?: string;
    requested_by?: string;
    converted_order?: string;
    currency?: string;
    search?: string;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
    page?: number;
    page_size?: number;
}

export interface PurchaseRequestCancelInput {
    reason: string;
}

export interface PurchaseRequestConvertInput {
    supplier: string;
    destination_warehouse?: string | null;
    reference?: string;
    priority?: string;
    currency?: string;
    expected_delivery_date?: string;
    notes?: string;
    external_reference?: string;
    lines?: Array<{
        product?: string | null;
        product_sku?: string;
        product_name: string;
        unit_of_measure?: string;
        quantity: string;
        unit_price: string;
        discount_percent?: string;
        tax_percent?: string;
        position?: number;
        notes?: string;
    }>;
}