export interface PurchaseOrderLine {
    id: string;
    purchase_order: string;
    product: string | null;
    product_sku: string;
    product_name: string;
    unit_of_measure: string;
    quantity: string;
    received_quantity: string;
    outstanding_quantity: string;
    unit_price: string;
    discount_percent: string;
    tax_percent: string;
    line_total: string;
    position: number;
    notes: string;
    created_at: string;
    updated_at: string;
}

export interface PurchaseOrderLineInput {
    id?: string;
    product?: string | null;
    product_sku?: string;
    product_name: string;
    unit_of_measure?: string;
    quantity: string;
    unit_price: string;
    discount_percent?: string;
    tax_percent?: string;
    position?: number;
    notes?: string;
}

export interface PurchaseOrderLineFilters {
    purchase_order?: string;
    product?: string;
    product_sku?: string;
    unit_of_measure?: string;
    has_outstanding?: boolean;
    fully_received?: boolean;
    partially_received?: boolean;
    search?: string;
    created_after?: string;
    created_before?: string;
}