// frontend/src/utils/catalog/decimals.ts

const DECIMAL_PATTERN = /^-?\d+(\.\d+)?$/;

export function isDecimalString(value: unknown): value is string {
    return typeof value === "string" && DECIMAL_PATTERN.test(value);
}

export function toDecimalString(value: string | number | null | undefined, fallback = "0"): string {
    if (value === null || value === undefined || value === "") return fallback;
    if (typeof value === "number") {
        if (!Number.isFinite(value)) return fallback;
        return value.toString();
    }
    const trimmed = value.trim();
    if (!DECIMAL_PATTERN.test(trimmed)) return fallback;
    return trimmed;
}

export function parseDecimal(value: string | null | undefined): number {
    if (value === null || value === undefined || value === "") return 0;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : 0;
}

export function decimalsEqual(a: string | null | undefined, b: string | null | undefined): boolean {
    return parseDecimal(a) === parseDecimal(b);
}

export function addDecimals(a: string | null | undefined, b: string | null | undefined, precision = 6): string {
    const result = parseDecimal(a) + parseDecimal(b);
    return result.toFixed(precision);
}

export function subtractDecimals(a: string | null | undefined, b: string | null | undefined, precision = 6): string {
    const result = parseDecimal(a) - parseDecimal(b);
    return result.toFixed(precision);
}

export function multiplyDecimals(a: string | null | undefined, b: string | null | undefined, precision = 6): string {
    const result = parseDecimal(a) * parseDecimal(b);
    return result.toFixed(precision);
}

export function isPositiveDecimal(value: string | null | undefined): boolean {
    return parseDecimal(value) > 0;
}

export function isNonNegativeDecimal(value: string | null | undefined): boolean {
    return parseDecimal(value) >= 0;
}

export function normalizeDecimalInput(raw: string, precision = 6): string {
    const cleaned = raw.replace(/[^0-9.-]/g, "");
    if (cleaned === "" || cleaned === "-" || cleaned === ".") return cleaned;
    const negative = cleaned.startsWith("-");
    const unsigned = negative ? cleaned.slice(1) : cleaned;
    const parts = unsigned.split(".");
    const whole = parts[0] ?? "";
    const fraction = parts[1] ?? "";
    const truncatedFraction = fraction.slice(0, precision);
    const normalized = truncatedFraction.length > 0 ? `${whole}.${truncatedFraction}` : whole;
    return negative ? `-${normalized}` : normalized;
}

export function formatDecimalForDisplay(value: string | null | undefined, precision = 2, fallback = "—"): string {
    if (value === null || value === undefined || value === "") return fallback;
    const parsed = parseDecimal(value);
    return parsed.toFixed(precision);
}