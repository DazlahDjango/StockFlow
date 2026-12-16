// frontend/src/types/reporting/topMoving.types.ts

export interface TopMovingRow {
    rank: number;
    product_id: string | null;
    product_name: string;
    sku: string;
    units_moved: string;
    movement_count: number;
}

export interface TopMovingData {
    days: number;
    rows: TopMovingRow[];
}