export type ReceiptLineStatus = "draft" | "posted" | "cancelled" | "reversed";

export interface GoodsReceiptLine {
    id: string;
    goods_receipt: string;
    purchase_order_line: string;
    product: string | null;
    product_sku: string;
    product_name: string;
    unit_of_measure: string;
    quantity: string;
    status: ReceiptLineStatus;
    position: number;
    notes: string;
    created_at: string;
    updated_at: string;
}

export interface GoodsReceiptLineInput {
    id?: string;
    purchase_order_line: string;
    product?: string | null;
    product_sku?: string;
    product_name?: string;
    unit_of_measure?: string;
    quantity: string;
    position?: number;
    notes?: string;
}

export interface GoodsReceiptLineFilters {
    goods_receipt?: string;
    purchase_order_line?: string;
    product?: string;
    product_sku?: string;
    unit_of_measure?: string;
    status?: ReceiptLineStatus | ReceiptLineStatus[];
    search?: string;
    created_after?: string;
    created_before?: string;
}