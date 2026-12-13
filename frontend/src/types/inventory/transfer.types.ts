export type TransferStatus = "draft" | "pending" | "approved" | "in_transit" | "completed" | "cancelled";

export interface StockTransferLine {
    id: string;
    product: string;
    quantity: string;
}

export interface StockTransfer {
    id: string;
    source_warehouse: string;
    destination_warehouse: string;
    status: TransferStatus;
    note: string;
    lines: StockTransferLine[];
    completed_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface TransferLinePayload {
    product: string;
    quantity: string;
}

export interface CreateTransferPayload {
    source_warehouse: string;
    destination_warehouse: string;
    lines: TransferLinePayload[];
    note?: string;
}