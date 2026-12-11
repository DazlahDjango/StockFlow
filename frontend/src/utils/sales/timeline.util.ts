// frontend/src/utils/sales/timeline.util.ts

import type { SalesOrder, SalesOrderStatus } from "../../types/sales/order.types";
import { describeOrderStatus } from "./status.util";

export interface TimelineEntry {
    id: string;
    timestamp: string;
    label: string;
    description: string;
    status: SalesOrderStatus | null;
    tone: "neutral" | "info" | "success" | "warning" | "danger";
}

const ORDER_TIMELINE_FIELDS: Array<{ key: keyof SalesOrder; label: string; status: SalesOrderStatus | null; tone: TimelineEntry["tone"] }> = [
    { key: "created_at", label: "Created", status: "draft", tone: "neutral" },
    { key: "confirmed_at", label: "Confirmed", status: "confirmed", tone: "info" },
    { key: "fulfilled_at", label: "Fulfilled", status: "fulfilled", tone: "info" },
    { key: "dispatched_at", label: "Dispatched", status: "dispatched", tone: "info" },
    { key: "completed_at", label: "Completed", status: "completed", tone: "success" },
    { key: "cancelled_at", label: "Cancelled", status: "cancelled", tone: "danger" },
];

export const buildOrderTimeline = (order: SalesOrder): TimelineEntry[] => {
    const entries: TimelineEntry[] = [];
    for (const field of ORDER_TIMELINE_FIELDS) {
        const value = order[field.key];
        if (typeof value === "string" && value) {
            entries.push({
                id: `${field.key}-${value}`,
                timestamp: value,
                label: field.label,
                description: field.status ? describeOrderStatus(field.status).label : field.label,
                status: field.status,
                tone: field.tone,
            });
        }
    }
    entries.sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime());
    return entries;
};

export const latestTimelineEntry = (entries: TimelineEntry[]): TimelineEntry | null => {
    if (entries.length === 0) return null;
    return entries[entries.length - 1] ?? null;
};