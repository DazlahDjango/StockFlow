export interface PurchaseRequestLine {
    id: string;
    purchase_request: string;
    product: string | null;
    product_sku: string;
    product_name: string;
    unit_of_measure: string;
    quantity: string;
    estimated_unit_price: string;
    line_total: string;
    position: number;
    notes: string;
    created_at: string;
    updated_at: string;
}

export interface PurchaseRequestLineInput {
    id?: string;
    product?: string | null;
    product_sku?: string;
    product_name: string;
    unit_of_measure?: string;
    quantity: string;
    estimated_unit_price?: string;
    position?: number;
    notes?: string;
}

export interface PurchaseRequestLineFilters {
    purchase_request?: string;
    product?: string;
    product_sku?: string;
    unit_of_measure?: string;
    search?: string;
    created_after?: string;
    created_before?: string;
}