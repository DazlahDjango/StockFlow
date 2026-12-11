// frontend/src/types/sales/fulfilment.types.ts

export type FulfilmentStatus =
    | "pending"
    | "picking"
    | "picked"
    | "packing"
    | "packed"
    | "ready_for_dispatch"
    | "dispatched"
    | "cancelled"
    | "failed";

export interface Fulfilment {
    id: string;
    tenant_id: string;
    fulfilment_number: string;
    order_id: string;
    warehouse_id: string | null;
    dispatch_id: string | null;
    status: FulfilmentStatus;
    quantity_required: string;
    quantity_fulfilled: string;
    started_at: string | null;
    picked_at: string | null;
    packed_at: string | null;
    dispatched_at: string | null;
    completed_at: string | null;
    assigned_to_id: string | null;
    notes: string;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
}

export interface FulfilmentListItem {
    id: string;
    fulfilment_number: string;
    order_id: string;
    warehouse_id: string | null;
    dispatch_id: string | null;
    status: FulfilmentStatus;
    quantity_required: string;
    quantity_fulfilled: string;
    started_at: string | null;
    picked_at: string | null;
    packed_at: string | null;
    dispatched_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface FulfilmentCreatePayload {
    order_id: string;
    warehouse_id?: string | null;
}

export interface FulfilmentPickStartPayload {
    assigned_to_id?: string | null;
}

export interface FulfilmentPickRecordPayload {
    quantity: string;
    notes?: string;
}

export interface FulfilmentPickCompletePayload {
    notes?: string;
}

export interface FulfilmentPickCancelPayload {
    reason: string;
}

export interface FulfilmentPackRecordPayload {
    quantity: string;
    notes?: string;
}

export interface FulfilmentPackCompletePayload {
    notes?: string;
}

export interface FulfilmentCancelPayload {
    reason: string;
}

export interface FulfilmentFailPayload {
    reason: string;
}

export interface FulfilmentReversePayload {
    reason: string;
}

export interface FulfilmentFilters {
    order_id?: string;
    warehouse_id?: string;
    status?: FulfilmentStatus[];
    active_only?: boolean;
}