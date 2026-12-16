// frontend/src/utils/reporting/dashboard.util.ts

import type { KpiData, StockSummaryData } from "../../types/reporting";
import { formatNumber, formatPercent, toNumber } from "./format.util";

export interface KpiCardValue {
    label: string;
    value: string;
    hint?: string;
    tone: "neutral" | "positive" | "negative" | "warning";
}

export const kpiCards = (kpi: KpiData, currency?: string): KpiCardValue[] => [
    {
        label: "Inventory value",
        value: kpi.total_inventory_value !== null ? formatNumber(kpi.total_inventory_value, { style: currency ? "currency" : "decimal", currency } as Intl.NumberFormatOptions) : "—",
        hint: kpi.total_inventory_value === null ? "Valuation not configured" : undefined,
        tone: "neutral",
    },
    {
        label: "Products",
        value: formatNumber(kpi.total_products),
        tone: "neutral",
    },
    {
        label: "Stock units",
        value: formatNumber(kpi.total_stock_units),
        tone: "neutral",
    },
    {
        label: "Low stock",
        value: formatNumber(kpi.low_stock_items),
        hint: kpi.low_stock_items > 0 ? "Needs attention" : undefined,
        tone: kpi.low_stock_items > 0 ? "warning" : "neutral",
    },
    {
        label: "Pending POs",
        value: formatNumber(kpi.pending_purchase_orders),
        tone: kpi.pending_purchase_orders > 0 ? "warning" : "neutral",
    },
    {
        label: "Stockouts",
        value: formatNumber(kpi.stockout_items),
        tone: kpi.stockout_items > 0 ? "negative" : "neutral",
    },
];

export const stockSummaryDelta = (summary: StockSummaryData): { net: number; tone: "positive" | "negative" | "neutral" } => {
    const net = toNumber(summary.net_change);
    const tone: "positive" | "negative" | "neutral" = net > 0 ? "positive" : net < 0 ? "negative" : "neutral";
    return { net, tone };
};

export const reservationRateLabel = (summary: StockSummaryData): string => formatPercent(summary.reservation_rate_pct, 1);

export const windowLabel = (days: number): string => (days === 1 ? "Last 24 hours" : `Last ${days} days`);