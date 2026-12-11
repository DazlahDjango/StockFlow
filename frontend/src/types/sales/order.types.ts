// frontend/src/types/sales/order.types.ts

export type SalesOrderStatus =
    | "draft"
    | "pending_approval"
    | "approved"
    | "confirmed"
    | "partially_reserved"
    | "reserved"
    | "partially_fulfilled"
    | "fulfilled"
    | "partially_dispatched"
    | "dispatched"
    | "completed"
    | "cancelled"
    | "returned"
    | "partially_returned"
    | "on_hold"
    | "expired";

export type SalesOrderLineStatus =
    | "pending"
    | "reserved"
    | "partially_reserved"
    | "picked"
    | "packed"
    | "dispatched"
    | "cancelled"
    | "returned"
    | "backordered";

export type SalesOrderPriority = "low" | "normal" | "high" | "urgent";
export type SalesOrderSource = "manual" | "api" | "import" | "quotation" | "repeat";
export type SalesOrderDiscountType = "none" | "percentage" | "fixed_amount" | "tiered";
export type SalesOrderTaxMode = "exclusive" | "inclusive" | "none";
export type SalesOrderPaymentTerms = "prepaid" | "due_on_receipt" | "net_7" | "net_15" | "net_30" | "net_45" | "net_60" | "net_90" | "custom";
export type SalesOrderShippingMethod = "pickup" | "standard" | "express" | "overnight" | "freight" | "courier" | "custom";
export type SalesOrderReservationPolicy = "none" | "on_confirm" | "on_approval" | "on_creation" | "manual";
export type SalesOrderApprovalStatus = "not_required" | "pending" | "approved" | "rejected" | "escalated";

export interface SalesOrder {
    id: string;
    tenant_id: string;
    order_number: string;
    external_reference: string;
    customer_id: string | null;
    customer_name: string;
    customer_email: string;
    customer_phone: string;
    warehouse_id: string | null;
    status: SalesOrderStatus;
    status_display: string;
    priority: SalesOrderPriority;
    priority_display: string;
    source: SalesOrderSource;
    approval_status: SalesOrderApprovalStatus;
    reservation_policy: SalesOrderReservationPolicy;
    payment_terms: SalesOrderPaymentTerms;
    shipping_method: SalesOrderShippingMethod;
    tax_mode: SalesOrderTaxMode;
    discount_type: SalesOrderDiscountType;
    currency: string;
    exchange_rate: string;
    subtotal: string;
    discount_amount: string;
    discount_percent: string;
    tax_amount: string;
    shipping_amount: string;
    total_amount: string;
    paid_amount: string;
    balance_due: string;
    total_ordered_quantity: string;
    total_fulfilled_quantity: string;
    total_dispatched_quantity: string;
    total_returned_quantity: string;
    expected_dispatch_at: string | null;
    confirmed_at: string | null;
    fulfilled_at: string | null;
    dispatched_at: string | null;
    completed_at: string | null;
    cancelled_at: string | null;
    expires_at: string | null;
    cancellation_reason: string;
    hold_reason: string;
    shipping_address: Record<string, unknown>;
    billing_address: Record<string, unknown>;
    contact_info: Record<string, unknown>;
    notes: string;
    internal_notes: string;
    tags: string[];
    metadata: Record<string, unknown>;
    version: number;
    approved_by_id: string | null;
    approved_at: string | null;
    assigned_to_id: string | null;
    lines?: SalesOrderLine[];
    created_at: string;
    updated_at: string;
    created_by_id: string | null;
    updated_by_id: string | null;
}

export interface SalesOrderListItem {
    id: string;
    order_number: string;
    external_reference: string;
    customer_id: string | null;
    customer_name: string;
    customer_name_display: string;
    warehouse_id: string | null;
    status: SalesOrderStatus;
    priority: SalesOrderPriority;
    source: SalesOrderSource;
    approval_status: SalesOrderApprovalStatus;
    currency: string;
    subtotal: string;
    discount_amount: string;
    tax_amount: string;
    shipping_amount: string;
    total_amount: string;
    balance_due: string;
    total_ordered_quantity: string;
    total_fulfilled_quantity: string;
    total_dispatched_quantity: string;
    expected_dispatch_at: string | null;
    expires_at: string | null;
    confirmed_at: string | null;
    dispatched_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface SalesOrderLine {
    id: string;
    tenant_id: string;
    order_id: string;
    position: number;
    product_id: string | null;
    product_variant_id: string | null;
    sku: string;
    product_name: string;
    unit_of_measure_id: string | null;
    warehouse_id: string | null;
    status: SalesOrderLineStatus;
    status_display?: string;
    quantity_ordered: string;
    quantity_reserved: string;
    quantity_fulfilled: string;
    quantity_dispatched: string;
    quantity_returned: string;
    quantity_backordered: string;
    unit_price: string;
    discount_type: SalesOrderDiscountType;
    discount_percent: string;
    discount_amount: string;
    tax_rate: string;
    tax_amount: string;
    subtotal: string;
    total_amount: string;
    unit_cost: string;
    notes: string;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
    created_by_id: string | null;
    updated_by_id: string | null;
}

export interface SalesOrderLineListItem {
    id: string;
    order_id: string;
    position: number;
    product_id: string | null;
    product_variant_id: string | null;
    sku: string;
    product_name: string;
    unit_of_measure_id: string | null;
    warehouse_id: string | null;
    status: SalesOrderLineStatus;
    status_display: string;
    quantity_ordered: string;
    quantity_reserved: string;
    quantity_fulfilled: string;
    quantity_dispatched: string;
    quantity_returned: string;
    quantity_backordered: string;
    unit_price: string;
    discount_type: SalesOrderDiscountType;
    discount_percent: string;
    discount_amount: string;
    tax_rate: string;
    tax_amount: string;
    subtotal: string;
    total_amount: string;
    created_at: string;
    updated_at: string;
}

export interface SalesOrderLineCreatePayload {
    sku: string;
    product_id?: string | null;
    product_variant_id?: string | null;
    product_name?: string;
    unit_of_measure_id?: string | null;
    warehouse_id?: string | null;
    quantity: string;
    unit_price: string;
    discount_type?: SalesOrderDiscountType;
    discount_percent?: string;
    tax_rate?: string;
    unit_cost?: string;
    notes?: string;
    metadata?: Record<string, unknown>;
}

export interface SalesOrderLineUpdatePayload {
    quantity?: string;
    unit_price?: string;
    discount_type?: SalesOrderDiscountType;
    discount_percent?: string;
    tax_rate?: string;
    notes?: string;
    metadata?: Record<string, unknown>;
}

export interface SalesOrderLineReorderPayload {
    order_id: string;
    line_ids: string[];
}

export interface SalesOrderCreatePayload {
    customer_id?: string | null;
    warehouse_id?: string | null;
    external_reference?: string;
    currency?: string;
    priority?: SalesOrderPriority;
    source?: SalesOrderSource;
    reservation_policy?: SalesOrderReservationPolicy;
    payment_terms?: SalesOrderPaymentTerms;
    shipping_method?: SalesOrderShippingMethod;
    tax_mode?: SalesOrderTaxMode;
    discount_type?: SalesOrderDiscountType;
    discount_percent?: string;
    discount_amount?: string;
    shipping_amount?: string;
    expected_dispatch_at?: string | null;
    expires_at?: string | null;
    shipping_address?: Record<string, unknown>;
    billing_address?: Record<string, unknown>;
    contact_info?: Record<string, unknown>;
    notes?: string;
    internal_notes?: string;
    tags?: string[];
    metadata?: Record<string, unknown>;
    lines: SalesOrderLineCreatePayload[];
    idempotency_key?: string;
}

export interface SalesOrderUpdatePayload {
    external_reference?: string;
    customer_id?: string | null;
    warehouse_id?: string | null;
    priority?: SalesOrderPriority;
    payment_terms?: SalesOrderPaymentTerms;
    shipping_method?: SalesOrderShippingMethod;
    tax_mode?: SalesOrderTaxMode;
    expected_dispatch_at?: string | null;
    expires_at?: string | null;
    shipping_address?: Record<string, unknown>;
    billing_address?: Record<string, unknown>;
    contact_info?: Record<string, unknown>;
    notes?: string;
    internal_notes?: string;
    tags?: string[];
    metadata?: Record<string, unknown>;
    assigned_to_id?: string | null;
}

export interface SalesOrderCancelPayload {
    reason: string;
    reason_details?: string;
    release_reservations?: boolean;
    restock_dispatched?: boolean;
}

export interface SalesOrderHoldPayload {
    reason?: string;
}

export interface SalesOrderConfirmPayload {
    skip_availability?: boolean;
}

export interface SalesOrderFilters {
    status?: SalesOrderStatus[];
    priority?: SalesOrderPriority[];
    source?: SalesOrderSource[];
    approval_status?: SalesOrderApprovalStatus[];
    payment_terms?: SalesOrderPaymentTerms[];
    shipping_method?: SalesOrderShippingMethod[];
    tax_mode?: SalesOrderTaxMode[];
    customer_id?: string;
    warehouse_id?: string;
    assigned_to?: string;
    created_by?: string;
    currency?: string;
    min_total?: string;
    max_total?: string;
    min_balance?: string;
    max_balance?: string;
    created_after?: string;
    created_before?: string;
    expected_dispatch_after?: string;
    expected_dispatch_before?: string;
    expires_after?: string;
    expires_before?: string;
    overdue?: boolean;
    open?: boolean;
    closed?: boolean;
    pending_approval?: boolean;
    on_hold?: boolean;
    search?: string;
    external_reference?: string;
    tags?: string[];
}

export interface SalesOrderPendingAvailabilityRow {
    line_id: string;
    sku: string;
    requested: string;
    available_quantity: string;
    shortfall: string;
}

export interface SalesOrderAllowedTransitions {
    transitions: SalesOrderStatus[];
}

export interface SalesOrderExportResponse {
    count: number;
    rows: SalesOrderListItem[];
}