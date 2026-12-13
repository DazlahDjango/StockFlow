import type { ReferenceType } from "./movement.types";

export type ReservationStatus = "active" | "committed" | "released" | "expired";

export interface StockReservation {
    id: string;
    product: string;
    warehouse: string;
    quantity: string;
    reference_type: ReferenceType;
    reference_id: string;
    status: ReservationStatus;
    expires_at: string | null;
    committed_movement: string | null;
    created_at: string;
    updated_at: string;
}

export interface CreateReservationPayload {
    product: string;
    warehouse: string;
    quantity: string;
    reference_type: ReferenceType;
    reference_id: string;
    expires_at?: string | null;
}