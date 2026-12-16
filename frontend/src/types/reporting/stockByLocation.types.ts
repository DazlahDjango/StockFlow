// frontend/src/types/reporting/stockByLocation.types.ts

export interface StockByLocationRow {
    warehouse_id: string | null;
    warehouse_name: string;
    total_on_hand: string;
    total_reserved: string;
    share_pct: number;
}

export interface StockByLocationData {
    rows: StockByLocationRow[];
}