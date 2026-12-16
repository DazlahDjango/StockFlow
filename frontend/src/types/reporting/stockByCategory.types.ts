// frontend/src/types/reporting/stockByCategory.types.ts

export interface StockByCategoryRow {
    category_id: string | null;
    category_name: string;
    quantity: string;
    share_pct: number;
}

export interface StockByCategoryData {
    rows: StockByCategoryRow[];
    total: string;
}