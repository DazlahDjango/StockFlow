// frontend/src/utils/reporting/chart.util.ts

import type { InventoryOverviewPoint, PurchaseOrderSummarySegment, StockByCategoryRow, WarehouseUtilizationRow } from "../../types/reporting";
import { toNumber } from "./format.util";

export interface LineSeriesPoint {
    date: string;
    value: number;
    label: string;
}

export interface DonutSlice {
    key: string;
    label: string;
    value: number;
    pct: number;
}

export const toInventoryOverviewSeries = (points: InventoryOverviewPoint[]): LineSeriesPoint[] => {
    return points
        .map((p) => ({
            date: p.date ?? "",
            value: toNumber(p.closing ?? p.stock_in ?? "0"),
            label: p.date ?? "",
        }))
        .filter((p) => p.date !== "");
};

export const toInventoryOverviewDeltaSeries = (points: InventoryOverviewPoint[]): { date: string; stock_in: number; stock_out: number }[] => {
    return points
        .filter((p) => p.date !== null)
        .map((p) => ({
            date: p.date as string,
            stock_in: toNumber(p.stock_in ?? "0"),
            stock_out: toNumber(p.stock_out ?? "0"),
        }));
};

export const toCategoryDonut = (rows: StockByCategoryRow[], total: string): DonutSlice[] => {
    const computedTotal = toNumber(total);
    return rows.map((row) => ({
        key: row.category_id ?? "uncategorized",
        label: row.category_name,
        value: toNumber(row.quantity),
        pct: computedTotal > 0 ? (toNumber(row.quantity) / computedTotal) * 100 : row.share_pct,
    }));
};

export const toPurchaseOrderDonut = (segments: PurchaseOrderSummarySegment[]): DonutSlice[] => {
    return segments.map((seg) => ({
        key: seg.status,
        label: seg.status,
        value: seg.count,
        pct: seg.pct,
    }));
};

export const groupWarehouseUtilization = (rows: WarehouseUtilizationRow[]): { warehouse: WarehouseUtilizationRow[]; location: WarehouseUtilizationRow[] } => {
    return {
        warehouse: rows.filter((r) => r.scope === "warehouse"),
        location: rows.filter((r) => r.scope === "location"),
    };
};

export const utilizationTone = (pct: number | null): "positive" | "warning" | "negative" | "neutral" => {
    if (pct === null) return "neutral";
    if (pct >= 90) return "negative";
    if (pct >= 75) return "warning";
    return "positive";
};