// frontend/src/utils/reporting/format.util.ts — patched
import type { DecimalString } from "../../types/reporting";

export const toNumber = (value: DecimalString | number | null | undefined, fallback = 0): number => {
    if (value === null || value === undefined) return fallback;
    const parsed = typeof value === "number" ? value : Number(value);
    return Number.isFinite(parsed) ? parsed : fallback;
};

export const formatNumber = (value: DecimalString | number | null | undefined, options?: Intl.NumberFormatOptions): string => {
    const n = toNumber(value, 0);
    return new Intl.NumberFormat(undefined, options).format(n);
};

export const formatCurrency = (value: DecimalString | number | null | undefined, currency: string, options?: Intl.NumberFormatOptions): string => {
    if (value === null || value === undefined) return "—";
    const n = toNumber(value, 0);
    return new Intl.NumberFormat(undefined, { style: "currency", currency, ...options }).format(n);
};

export const formatPercent = (value: number | null | undefined, digits = 1): string => {
    if (value === null || value === undefined) return "—";
    return `${value.toFixed(digits)}%`;
};

export const formatQuantity = (value: DecimalString | number | null | undefined, digits = 4): string => {
    if (value === null || value === undefined) return "0";
    const str = typeof value === "string" ? value : value.toString();
    if (!str.includes(".")) return str;
    const parts = str.split(".");
    const whole = parts[0] ?? "0";
    const fraction = parts[1] ?? "";
    const trimmed = fraction.replace(/0+$/, "");
    if (!trimmed) return whole;
    return `${whole}.${trimmed.slice(0, digits)}`;
};

export const formatDate = (value: string | null | undefined): string => {
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "—";
    return new Intl.DateTimeFormat(undefined, { year: "numeric", month: "short", day: "2-digit" }).format(date);
};

export const formatDateTime = (value: string | null | undefined): string => {
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "—";
    return new Intl.DateTimeFormat(undefined, { year: "numeric", month: "short", day: "2-digit", hour: "2-digit", minute: "2-digit" }).format(date);
};

export const formatRelativeTime = (value: string | null | undefined): string => {
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "—";
    const diffMs = Date.now() - date.getTime();
    const seconds = Math.floor(diffMs / 1000);
    if (seconds < 60) return "just now";
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes}m ago`;
    const hours = Math.floor(minutes / 60);
    if (hours < 24) return `${hours}h ago`;
    const days = Math.floor(hours / 24);
    if (days < 30) return `${days}d ago`;
    return formatDate(value);
};

export const toIsoDate = (value: Date): string => {
    const y = value.getFullYear();
    const m = String(value.getMonth() + 1).padStart(2, "0");
    const d = String(value.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
};

export const fileSizeLabel = (bytes: number | null | undefined): string => {
    if (bytes === null || bytes === undefined) return "—";
    const units = ["B", "KB", "MB", "GB"];
    let size = bytes;
    let unitIndex = 0;
    while (size >= 1024 && unitIndex < units.length - 1) {
        size /= 1024;
        unitIndex += 1;
    }
    return `${size.toFixed(unitIndex === 0 ? 0 : 1)} ${units[unitIndex]}`;
};