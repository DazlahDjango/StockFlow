// frontend/src/types/sales/reservation.types.ts

export type ReservationStatus = "active" | "partially_consumed" | "consumed" | "released" | "expired" | "cancelled";

export interface Reservation {
    id: string;
    tenant_id: string;
    order_id: string;
    line_id: string;
    product_id: string | null;
    product_variant_id: string | null;
    warehouse_id: string | null;
    stock_reservation_id: string | null;
    reference: string;
    status: ReservationStatus;
    quantity_reserved: string;
    quantity_consumed: string;
    quantity_released: string;
    expires_at: string | null;
    released_at: string | null;
    consumed_at: string | null;
    release_reason: string;
    notes: string;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
}

export interface ReservationListItem {
    id: string;
    order_id: string;
    line_id: string;
    product_id: string | null;
    warehouse_id: string | null;
    reference: string;
    status: ReservationStatus;
    quantity_reserved: string;
    quantity_consumed: string;
    quantity_released: string;
    expires_at: string | null;
    released_at: string | null;
    consumed_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface ReservationCreatePayload {
    order_id: string;
    line_id?: string | null;
    quantity?: string;
    expires_at?: string | null;
}

export interface ReservationReleasePayload {
    reason?: string;
    quantity?: string;
}

export interface ReservationReserveOrderPayload {
    order_id: string;
}

export interface ReservationFilters {
    order_id?: string;
    line_id?: string;
    product_id?: string;
    status?: ReservationStatus[];
    search?: string;
    active_only?: boolean;
    expiring_before?: string;
    created_after?: string;
    created_before?: string;
}