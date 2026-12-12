import type { PurchaseOrderLine, PurchaseOrderLineInput } from "./purchaseOrderLine.types";

export type PurchaseOrderStatus = "draft" | "submitted" | "pending_approval" | "approved" | "rejected" | "partially_received" | "fully_received" | "closed" | "cancelled";

export type ProcurementPriority = "low" | "normal" | "high" | "urgent";

export interface PurchaseOrder {
    id: string;
    reference: string;
    status: PurchaseOrderStatus;
    priority: ProcurementPriority;
    supplier: string;
    supplier_reference: string;
    destination_warehouse: string | null;
    source_request: string | null;
    requested_by: string | null;
    approved_by: string | null;
    currency: string;
    expected_delivery_date: string | null;
    tracking_number: string;
    notes: string;
    external_reference: string;
    submitted_at: string | null;
    approved_at: string | null;
    rejected_at: string | null;
    cancelled_at: string | null;
    closed_at: string | null;
    lines: PurchaseOrderLine[];
    created_at: string;
    updated_at: string;
}

export interface PurchaseOrderListItem {
    id: string;
    reference: string;
    status: PurchaseOrderStatus;
    priority: ProcurementPriority;
    supplier: string;
    destination_warehouse: string | null;
    currency: string;
    expected_delivery_date: string | null;
    line_count: number;
    total_quantity: string;
    received_quantity: string;
    order_total: string;
    receipt_count: number;
    pending_approval_count: number;
    approved_approval_count: number;
    rejected_approval_count: number;
    created_at: string;
    updated_at: string;
}

export interface PurchaseOrderInput {
    reference?: string;
    supplier: string;
    supplier_reference?: string;
    destination_warehouse?: string | null;
    source_request?: string | null;
    priority?: ProcurementPriority;
    currency?: string;
    expected_delivery_date?: string | null;
    tracking_number?: string;
    notes?: string;
    external_reference?: string;
    lines?: PurchaseOrderLineInput[];
}

export interface PurchaseOrderUpdateInput {
    supplier?: string;
    supplier_reference?: string;
    destination_warehouse?: string | null;
    priority?: ProcurementPriority;
    currency?: string;
    expected_delivery_date?: string | null;
    tracking_number?: string;
    notes?: string;
    external_reference?: string;
    lines?: PurchaseOrderLineInput[];
}

export interface PurchaseOrderFilters {
    status?: PurchaseOrderStatus | PurchaseOrderStatus[];
    priority?: ProcurementPriority | ProcurementPriority[];
    supplier?: string;
    destination_warehouse?: string;
    source_request?: string;
    approved_by?: string;
    requested_by?: string;
    currency?: string;
    expected_delivery_after?: string;
    expected_delivery_before?: string;
    overdue?: boolean;
    search?: string;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
    page?: number;
    page_size?: number;
}

export interface PurchaseOrderApproveInput {
    note?: string;
}

export interface PurchaseOrderRejectInput {
    reason: string;
}

export interface PurchaseOrderCancelInput {
    reason: string;
}