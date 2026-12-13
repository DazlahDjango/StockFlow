import type { MovementType } from "./reason.types";

export type MovementDirection = "in" | "out" | "neutral";
export type ReferenceType = "purchase_order" | "goods_receipt" | "sales_order" | "transfer" | "adjustment" | "count" | "return" | "reversal" | "manual";

export interface StockMovement {
    id: string;
    product: string;
    warehouse: string;
    movement_type: MovementType;
    direction: MovementDirection;
    quantity: string;
    reference_type: ReferenceType;
    reference_id: string;
    reason: string | null;
    reason_code: string | null;
    note: string;
    occurred_at: string;
    idempotency_key: string;
    created_at: string;
    created_by: string | null;
}

export interface StockMovementPayload {
    product: string;
    warehouse: string;
    movement_type: MovementType;
    quantity: string;
    reference_type: ReferenceType;
    reference_id: string;
    reason?: string | null;
    note?: string;
    occurred_at?: string;
    idempotency_key: string;
}

export interface MovementHistoryEntry {
    movement_id: string;
    movement_type: MovementType;
    direction: MovementDirection;
    quantity: string;
    reference_type: ReferenceType;
    reference_id: string;
    occurred_at: string;
    reason_id: string;
    note: string;
}

export interface BalanceExplanation {
    product_id: string;
    warehouse_id: string;
    final_balance: string;
    steps: MovementHistoryEntry[];
}