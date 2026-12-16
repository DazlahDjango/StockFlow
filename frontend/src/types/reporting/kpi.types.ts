// frontend/src/types/reporting/kpi.types.ts

import type { DecimalString } from "./common.types";

export interface KpiData {
    total_inventory_value: DecimalString | null;
    total_products: number;
    total_stock_units: DecimalString;
    low_stock_items: number;
    pending_purchase_orders: number;
    stockout_items: number;
    window_days: number;
}