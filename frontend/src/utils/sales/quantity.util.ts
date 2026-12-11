// frontend/src/utils/sales/quantity.util.ts

const DEFAULT_QUANTITY_PRECISION = 3;

export const parseQuantity = (value: string | number | null | undefined): number => {
    if (value === null || value === undefined || value === "") return 0;
    const parsed = typeof value === "number" ? value : Number.parseFloat(String(value));
    return Number.isFinite(parsed) ? parsed : 0;
};

export const roundQuantity = (value: string | number | null | undefined, precision: number = DEFAULT_QUANTITY_PRECISION): string => {
    const parsed = parseQuantity(value);
    return parsed.toFixed(precision);
};

export const formatQuantity = (value: string | number | null | undefined, options?: { precision?: number; uom?: string }): string => {
    const precision = options?.precision ?? DEFAULT_QUANTITY_PRECISION;
    const rounded = roundQuantity(value, precision);
    const trimmed = rounded.replace(/\.?0+$/, "") || "0";
    return options?.uom ? `${trimmed} ${options.uom}` : trimmed;
};

export const addQuantity = (...values: Array<string | number | null | undefined>): string => {
    const sum = values.reduce<number>((acc, value) => acc + parseQuantity(value), 0);
    return sum.toFixed(DEFAULT_QUANTITY_PRECISION);
};

export const subtractQuantity = (a: string | number | null | undefined, b: string | number | null | undefined): string => {
    return (parseQuantity(a) - parseQuantity(b)).toFixed(DEFAULT_QUANTITY_PRECISION);
};

export const multiplyQuantity = (value: string | number | null | undefined, factor: string | number | null | undefined): string => {
    return (parseQuantity(value) * parseQuantity(factor)).toFixed(DEFAULT_QUANTITY_PRECISION);
};

export const isZeroQuantity = (value: string | number | null | undefined): boolean => {
    return Math.abs(parseQuantity(value)) < 0.0005;
};

export const isPositiveQuantity = (value: string | number | null | undefined): boolean => {
    return parseQuantity(value) > 0.0005;
};

export const clampQuantityNonNegative = (value: string | number | null | undefined): string => {
    const parsed = parseQuantity(value);
    return (parsed < 0 ? 0 : parsed).toFixed(DEFAULT_QUANTITY_PRECISION);
};

export const minQuantity = (a: string | number | null | undefined, b: string | number | null | undefined): string => {
    const qa = parseQuantity(a);
    const qb = parseQuantity(b);
    return (qa < qb ? qa : qb).toFixed(DEFAULT_QUANTITY_PRECISION);
};