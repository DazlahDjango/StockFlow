// frontend/src/types/sales/cancellation.types.ts

export type CancellationReason =
    | "customer_request"
    | "out_of_stock"
    | "payment_failed"
    | "pricing_error"
    | "duplicate_order"
    | "fraud_suspected"
    | "policy_violation"
    | "other";

export type CancellationStatus = "requested" | "approved" | "rejected" | "completed";

export interface Cancellation {
    id: string;
    tenant_id: string;
    order_id: string;
    reference: string;
    status: CancellationStatus;
    reason: CancellationReason;
    reason_details: string;
    requested_by_id: string | null;
    requested_at: string | null;
    approved_by_id: string | null;
    approved_at: string | null;
    rejected_by_id: string | null;
    rejected_at: string | null;
    rejection_reason: string;
    completed_at: string | null;
    release_reservations: boolean;
    restock_dispatched: boolean;
    notes: string;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
}

export interface CancellationListItem {
    id: string;
    order_id: string;
    reference: string;
    status: CancellationStatus;
    reason: CancellationReason;
    requested_by_id: string | null;
    requested_at: string | null;
    approved_by_id: string | null;
    approved_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface CancellationRequestPayload {
    order_id: string;
    reason: CancellationReason;
    reason_details?: string;
}

export interface CancellationRejectPayload {
    reason: string;
}

export interface CancellationApprovePayload {
    notes?: string;
}

export interface CancellationFilters {
    order_id?: string;
    status?: CancellationStatus[];
    reason?: CancellationReason[];
    requested_by?: string;
    approved_by?: string;
    reference?: string;
    search?: string;
    pending?: boolean;
    resolved?: boolean;
    created_after?: string;
    created_before?: string;
}