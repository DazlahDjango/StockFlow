// frontend/src/types/reporting/warehouseUtilization.types.ts

export interface WarehouseUtilizationRow {
    scope: "warehouse" | "location" | string;
    warehouse_id: string;
    location_id: string | null;
    unit: string;
    capacity: number;
    used: number;
    utilization_pct: number | null;
}

export interface WarehouseUtilizationData {
    rows: WarehouseUtilizationRow[];
}