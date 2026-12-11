// frontend/src/types/sales/dispatch.types.ts

export type DispatchStatus = "draft" | "ready" | "in_transit" | "delivered" | "failed" | "returned" | "cancelled";

export interface Dispatch {
    id: string;
    tenant_id: string;
    dispatch_number: string;
    order_id: string;
    fulfilment_id: string | null;
    customer_id: string | null;
    warehouse_id: string | null;
    status: DispatchStatus;
    carrier: string;
    tracking_number: string;
    shipping_method: string;
    quantity_dispatched: string;
    dispatched_at: string | null;
    expected_delivery_at: string | null;
    delivered_at: string | null;
    failed_at: string | null;
    returned_at: string | null;
    cancelled_at: string | null;
    shipped_from: Record<string, unknown>;
    shipped_to: Record<string, unknown>;
    notes: string;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
}

export interface DispatchListItem {
    id: string;
    dispatch_number: string;
    order_id: string;
    fulfilment_id: string | null;
    customer_id: string | null;
    warehouse_id: string | null;
    status: DispatchStatus;
    carrier: string;
    tracking_number: string;
    quantity_dispatched: string;
    dispatched_at: string | null;
    expected_delivery_at: string | null;
    delivered_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface DispatchCreatePayload {
    fulfilment_id: string;
    carrier?: string;
    tracking_number?: string;
    expected_delivery_at?: string | null;
    shipped_to?: Record<string, unknown>;
}

export interface DispatchDeliverPayload {
    notes?: string;
}

export interface DispatchFailPayload {
    reason: string;
}

export interface DispatchCancelPayload {
    reason: string;
}

export interface DispatchFilters {
    order_id?: string;
    fulfilment_id?: string;
    customer_id?: string;
    warehouse_id?: string;
    status?: DispatchStatus[];
    carrier?: string;
    tracking_number?: string;
    search?: string;
    dispatched_after?: string;
    dispatched_before?: string;
    expected_delivery_after?: string;
    expected_delivery_before?: string;
    delivered_after?: string;
    delivered_before?: string;
    active_only?: boolean;
    in_transit?: boolean;
}