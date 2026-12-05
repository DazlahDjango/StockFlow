// frontend/src/utils/catalog/formatters.ts

import { formatDecimalForDisplay } from "./decimals";

export function formatPrice(value: string | null | undefined, currency?: string | null, precision = 2, fallback = "—"): string {
    if (value === null || value === undefined || value === "") return fallback;
    const formatted = formatDecimalForDisplay(value, precision, fallback);
    if (formatted === fallback) return fallback;
    return currency ? `${formatted} ${currency}` : formatted;
}

export function formatWeight(value: string | null | undefined, precision = 2, fallback = "—"): string {
    if (value === null || value === undefined || value === "") return fallback;
    const formatted = formatDecimalForDisplay(value, precision, fallback);
    if (formatted === fallback) return fallback;
    return `${formatted} kg`;
}

export function formatDimension(value: string | null | undefined, precision = 2, fallback = "—"): string {
    if (value === null || value === undefined || value === "") return fallback;
    const formatted = formatDecimalForDisplay(value, precision, fallback);
    if (formatted === fallback) return fallback;
    return `${formatted} cm`;
}

export function formatDimensions(length: string | null | undefined, width: string | null | undefined, height: string | null | undefined, precision = 2, fallback = "—"): string {
    const hasAny = [length, width, height].some((v) => v !== null && v !== undefined && v !== "");
    if (!hasAny) return fallback;
    const l = formatDecimalForDisplay(length, precision, "0");
    const w = formatDecimalForDisplay(width, precision, "0");
    const h = formatDecimalForDisplay(height, precision, "0");
    return `${l} × ${w} × ${h} cm`;
}

export function formatBytes(value: number | null | undefined, fallback = "—"): string {
    if (value === null || value === undefined || value === 0) return fallback;
    if (value < 1024) return `${value} B`;
    if (value < 1024 * 1024) return `${(value / 1024).toFixed(1)} KB`;
    return `${(value / (1024 * 1024)).toFixed(1)} MB`;
}

export function formatCount(value: number | null | undefined, fallback = "0"): string {
    if (value === null || value === undefined) return fallback;
    return value.toLocaleString();
}

export function formatDateTime(value: string | null | undefined, fallback = "—"): string {
    if (!value) return fallback;
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return fallback;
    return date.toLocaleString();
}

export function formatDate(value: string | null | undefined, fallback = "—"): string {
    if (!value) return fallback;
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return fallback;
    return date.toLocaleDateString();
}

export function truncateText(value: string | null | undefined, maxLength = 60, fallback = "—"): string {
    if (!value) return fallback;
    if (value.length <= maxLength) return value;
    return `${value.slice(0, maxLength).trimEnd()}…`;
}