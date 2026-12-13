export type CountStatus = "open" | "submitted" | "reviewed" | "posted" | "cancelled";

export interface StockCountLine {
    id: string;
    product: string;
    book_quantity: string;
    counted_quantity: string;
    variance: string;
    applied_movement: string | null;
}

export interface StockCount {
    id: string;
    warehouse: string;
    status: CountStatus;
    note: string;
    lines: StockCountLine[];
    opened_at: string;
    posted_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface StockCountEntryPayload {
    product: string;
    counted_quantity: string;
    book_quantity?: string;
}

export interface CreateCountPayload {
    warehouse: string;
    products?: string[];
    note?: string;
}

export interface SubmitCountPayload {
    entries: StockCountEntryPayload[];
}

export interface VarianceReport {
    count_id: string;
    entries: {
        product_id: string;
        book_quantity: string;
        counted_quantity: string;
        variance: string;
    }[];
    total_positive: string;
    total_negative: string;
    has_variance: boolean;
}