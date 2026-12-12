import type { GoodsReceiptLine, GoodsReceiptLineInput } from "./goodsReceiptLine.types";

export type GoodsReceiptStatus = "draft" | "posted" | "partially_posted" | "cancelled" | "reversed";

export interface GoodsReceipt {
    id: string;
    reference: string;
    status: GoodsReceiptStatus;
    purchase_order: string;
    supplier: string;
    warehouse: string;
    received_by: string | null;
    posted_by: string | null;
    supplier_reference: string;
    tracking_number: string;
    notes: string;
    external_reference: string;
    received_at: string | null;
    posted_at: string | null;
    cancelled_at: string | null;
    reversed_at: string | null;
    lines: GoodsReceiptLine[];
    created_at: string;
    updated_at: string;
}

export interface GoodsReceiptListItem {
    id: string;
    reference: string;
    status: GoodsReceiptStatus;
    purchase_order: string;
    supplier: string;
    warehouse: string;
    tracking_number: string;
    line_count: number;
    total_quantity: string;
    received_at: string | null;
    posted_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface GoodsReceiptInput {
    reference?: string;
    purchase_order: string;
    supplier?: string;
    warehouse?: string;
    supplier_reference?: string;
    tracking_number?: string;
    notes?: string;
    external_reference?: string;
    lines?: GoodsReceiptLineInput[];
}

export interface GoodsReceiptUpdateInput {
    warehouse?: string;
    supplier_reference?: string;
    tracking_number?: string;
    notes?: string;
    external_reference?: string;
    lines?: GoodsReceiptLineInput[];
}

export interface GoodsReceiptFilters {
    status?: GoodsReceiptStatus | GoodsReceiptStatus[];
    purchase_order?: string;
    supplier?: string;
    warehouse?: string;
    received_by?: string;
    posted_by?: string;
    tracking_number?: string;
    received_after?: string;
    received_before?: string;
    posted_after?: string;
    posted_before?: string;
    search?: string;
    created_after?: string;
    created_before?: string;
    page?: number;
    page_size?: number;
}

export interface GoodsReceiptCancelInput {
    reason: string;
}

export interface GoodsReceiptReverseInput {
    reason: string;
}