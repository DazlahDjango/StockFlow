export type AdjustmentStatus = "draft" | "pending_approval" | "approved" | "posted" | "rejected" | "cancelled";

export interface StockAdjustmentLine {
    id: string;
    product: string;
    quantity: string;
    book_quantity: string;
    applied_movement: string | null;
}

export interface StockAdjustment {
    id: string;
    warehouse: string;
    reason: string;
    status: AdjustmentStatus;
    note: string;
    lines: StockAdjustmentLine[];
    posted_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface AdjustmentLinePayload {
    product: string;
    quantity: string;
    book_quantity?: string;
}

export interface CreateAdjustmentPayload {
    warehouse: string;
    reason: string;
    lines: AdjustmentLinePayload[];
    note?: string;
}