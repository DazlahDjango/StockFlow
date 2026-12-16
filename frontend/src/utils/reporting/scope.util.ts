// frontend/src/utils/reporting/scope.util.ts — patched
import { REPORTING_DEFAULT_DAYS, REPORTING_MAX_DAYS } from "../../constants/api/reporting";
import { toIsoDate } from "./format.util";

export interface DateRange {
    start: string;
    end: string;
}

export interface ScopeExtra {
    days?: number;
    warehouseIds?: number[];
    extra?: Record<string, string | number | undefined>;
}

export const defaultDateRange = (days = REPORTING_DEFAULT_DAYS): DateRange => {
    const end = new Date();
    const start = new Date(end.getTime() - (days - 1) * 24 * 60 * 60 * 1000);
    return { start: toIsoDate(start), end: toIsoDate(end) };
};

export const validateDateRange = (range: DateRange): DateRange => {
    const start = new Date(range.start);
    const end = new Date(range.end);
    if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime())) return defaultDateRange();
    if (start > end) return { start: range.end, end: range.start };
    const spanDays = Math.floor((end.getTime() - start.getTime()) / (24 * 60 * 60 * 1000)) + 1;
    if (spanDays > REPORTING_MAX_DAYS) {
        const capped = new Date(start.getTime() + (REPORTING_MAX_DAYS - 1) * 24 * 60 * 60 * 1000);
        return { start: range.start, end: toIsoDate(capped) };
    }
    return { start: range.start, end: range.end };
};

export const rangeToParams = (range: DateRange, extra?: Record<string, string | number | undefined>): URLSearchParams => {
    const params = new URLSearchParams();
    if (range.start) params.set("start_date", range.start);
    if (range.end) params.set("end_date", range.end);
    if (extra) {
        Object.entries(extra).forEach(([key, value]) => {
            if (value !== undefined && value !== null && value !== "") params.set(key, String(value));
        });
    }
    return params;
};

export const paramsToQueryString = (params?: Record<string, string | number | boolean | undefined | null | number[]>): string => {
    if (!params) return "";
    const usp = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
        if (value === undefined || value === null || value === "") return;
        if (Array.isArray(value)) {
            if (value.length === 0) return;
            usp.set(key, value.join(","));
            return;
        }
        usp.set(key, String(value));
    });
    const str = usp.toString();
    return str ? `?${str}` : "";
};

export const parseWarehouseHeader = (value: string | null | undefined): number[] | undefined => {
    if (!value) return undefined;
    const parts = value.split(/[;,\s]+/).map((s) => s.trim()).filter(Boolean);
    const ids = parts.map((p) => Number(p)).filter((n) => Number.isFinite(n) && n > 0);
    return ids.length > 0 ? ids : undefined;
};

export const buildScopeParams = (range: DateRange, options?: ScopeExtra): URLSearchParams => {
    const extra: Record<string, string | number | undefined> = { ...(options?.extra ?? {}) };
    if (options?.days !== undefined) extra["days"] = options.days;
    if (options?.warehouseIds && options.warehouseIds.length > 0) extra["warehouse_ids"] = options.warehouseIds.join(",");
    return rangeToParams(range, extra);
};

export const daysBetween = (range: DateRange): number => {
    const start = new Date(range.start);
    const end = new Date(range.end);
    return Math.floor((end.getTime() - start.getTime()) / (24 * 60 * 60 * 1000)) + 1;
};

export const rangeLabel = (range: DateRange): string => {
    if (range.start === range.end) return range.start;
    return `${range.start} → ${range.end}`;
};