// frontend/src/types/sales/return.types.ts

export type ReturnStatus =
    | "requested"
    | "pending_approval"
    | "approved"
    | "rejected"
    | "receiving"
    | "received"
    | "inspecting"
    | "restocked"
    | "written_off"
    | "completed"
    | "cancelled";

export type ReturnReason =
    | "damaged"
    | "defective"
    | "wrong_item"
    | "not_as_described"
    | "customer_changed_mind"
    | "late_delivery"
    | "quality_issue"
    | "over_shipped"
    | "other";

export type ReturnDisposition = "restock" | "quarantine" | "scrap" | "return_to_supplier" | "repair" | "pending_inspection";

export interface ReturnOrder {
    id: string;
    tenant_id: string;
    return_number: string;
    order_id: string;
    dispatch_id: string | null;
    customer_id: string | null;
    warehouse_id: string | null;
    status: ReturnStatus;
    reason: ReturnReason;
    reason_details: string;
    requested_at: string | null;
    requested_by_id: string | null;
    approved_at: string | null;
    approved_by_id: string | null;
    rejected_at: string | null;
    rejected_by_id: string | null;
    rejection_reason: string;
    received_at: string | null;
    completed_at: string | null;
    quantity_returned: string;
    quantity_restocked: string;
    quantity_written_off: string;
    refund_amount: string;
    restock_fee: string;
    currency: string;
    notes: string;
    internal_notes: string;
    metadata: Record<string, unknown>;
    lines?: ReturnOrderLine[];
    created_at: string;
    updated_at: string;
}

export interface ReturnOrderListItem {
    id: string;
    return_number: string;
    order_id: string;
    dispatch_id: string | null;
    customer_id: string | null;
    warehouse_id: string | null;
    status: ReturnStatus;
    reason: ReturnReason;
    quantity_returned: string;
    refund_amount: string;
    requested_at: string | null;
    approved_at: string | null;
    received_at: string | null;
    completed_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface ReturnOrderLine {
    id: string;
    tenant_id: string;
    return_order_id: string;
    order_line_id: string | null;
    position: number;
    product_id: string | null;
    product_variant_id: string | null;
    sku: string;
    product_name: string;
    warehouse_id: string | null;
    disposition: ReturnDisposition;
    quantity_returned: string;
    quantity_processed: string;
    unit_price: string;
    refund_amount: string;
    restock_fee: string;
    restocked_at: string | null;
    inspected_at: string | null;
    inspected_by_id: string | null;
    stock_movement_id: string | null;
    notes: string;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
}

export interface ReturnOrderLineListItem {
    id: string;
    return_order_id: string;
    order_line_id: string | null;
    position: number;
    product_id: string | null;
    sku: string;
    product_name: string;
    warehouse_id: string | null;
    disposition: ReturnDisposition;
    quantity_returned: string;
    quantity_processed: string;
    unit_price: string;
    refund_amount: string;
    created_at: string;
    updated_at: string;
}

export interface ReturnOrderLineCreatePayload {
    order_line_id?: string | null;
    sku: string;
    product_id?: string | null;
    product_variant_id?: string | null;
    product_name?: string;
    warehouse_id?: string | null;
    quantity: string;
    unit_price?: string;
    restock_fee?: string;
    notes?: string;
    metadata?: Record<string, unknown>;
}

export interface ReturnOrderCreatePayload {
    order_id: string;
    dispatch_id?: string | null;
    warehouse_id?: string | null;
    reason: ReturnReason;
    reason_details?: string;
    notes?: string;
    lines: ReturnOrderLineCreatePayload[];
}

export interface ReturnOrderUpdateLinesPayload {
    lines: ReturnOrderLineCreatePayload[];
}

export interface ReturnOrderDecisionPayload {
    action: "approve" | "reject" | "receive" | "complete";
    reason?: string;
    notes?: string;
}

export interface ReturnOrderReceivePayload {
    notes?: string;
}

export interface ReturnOrderLineReceivedPayload {
    line_id: string;
    quantity: string;
    notes?: string;
}

export interface ReturnOrderCompleteInspectionPayload {
    notes?: string;
}

export interface ReturnOrderLineDispositionPayload {
    line_id: string;
    disposition: ReturnDisposition;
    notes?: string;
}

export interface ReturnOrderBulkDispositionPayload {
    dispositions: Record<string, ReturnDisposition>;
}

export interface ReturnOrderWriteOffPayload {
    reason?: string;
}

export interface ReturnOrderCancelPayload {
    reason: string;
}

export interface ReturnOrderReversePayload {
    reason: string;
}

export interface ReturnReasonEntry {
    value: string;
    label: string;
}

export interface ReturnReasonListResponse {
    reasons: ReturnReasonEntry[];
    dispositions: ReturnReasonEntry[];
}

export interface ReturnOrderFilters {
    order_id?: string;
    dispatch_id?: string;
    customer_id?: string;
    warehouse_id?: string;
    status?: ReturnStatus[];
    reason?: ReturnReason[];
    return_number?: string;
    requested_by?: string;
    approved_by?: string;
    search?: string;
    open?: boolean;
    requiring_approval?: boolean;
    requiring_receipt?: boolean;
    requiring_inspection?: boolean;
    created_after?: string;
    created_before?: string;
    min_refund?: string;
    max_refund?: string;
    currency?: string;
}