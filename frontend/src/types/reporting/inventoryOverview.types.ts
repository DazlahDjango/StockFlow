// frontend/src/types/reporting/inventoryOverview.types.ts

export interface InventoryOverviewPoint {
    date: string | null;
    warehouse_id?: string | null;
    product_id?: string | null;
    opening?: string;
    stock_in?: string;
    stock_out?: string;
    closing?: string;
}

export interface InventoryOverviewData {
    source: "snapshot" | "live";
    series: InventoryOverviewPoint[];
    days: number;
}