export type MovementType = "receipt" | "issue" | "transfer_out" | "transfer_in" | "adjustment_in" | "adjustment_out" | "count_variance" | "return_in" | "return_out" | "reversal";

export interface StockMovementReason {
    id: string;
    code: string;
    label: string;
    movement_type: MovementType;
    is_system: boolean;
    is_active: boolean;
    created_at: string;
    updated_at: string;
}

export interface CreateStockMovementReasonPayload {
    code: string;
    label: string;
    movement_type: MovementType;
    is_active?: boolean;
}

export interface UpdateStockMovementReasonPayload extends Partial<CreateStockMovementReasonPayload> { }