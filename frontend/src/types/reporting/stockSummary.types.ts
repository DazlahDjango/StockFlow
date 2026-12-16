// frontend/src/types/reporting/stockSummary.types.ts

import type { DecimalString } from "./common.types";

export interface StockSummaryData {
    stock_in: DecimalString;
    stock_out: DecimalString;
    net_change: DecimalString;
    total_stock_value: DecimalString | null;
    total_on_hand: DecimalString;
    total_reserved: DecimalString;
    total_available: DecimalString;
    reservation_rate_pct: number;
    days: number;
}