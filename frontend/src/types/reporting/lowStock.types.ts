// frontend/src/types/reporting/lowStock.types.ts

export interface LowStockRow {
    product_id: string;
    product_name: string;
    sku: string;
    warehouse_id: string;
    warehouse_name: string;
    current_quantity: string;
    reorder_threshold: string;
}

export interface LowStockData {
    threshold: string;
    rows: LowStockRow[];
}