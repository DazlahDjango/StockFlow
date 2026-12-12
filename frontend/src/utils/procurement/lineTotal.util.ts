const SCALE = 4n;
const DECIMAL_FACTOR = 10n ** SCALE;
const PERCENT_FACTOR = 100n;

const toScaled = (value: string | number | bigint | null | undefined): bigint => {
    if (value === null || value === undefined || value === "") {
        return 0n;
    }
    const normalized = typeof value === "bigint" ? value : BigInt(Math.round(Number(value) * Number(DECIMAL_FACTOR)));
    return normalized;
};

const fromScaled = (value: bigint): string => {
    const negative = value < 0n;
    const absolute = negative ? -value : value;
    const whole = absolute / DECIMAL_FACTOR;
    const fraction = absolute % DECIMAL_FACTOR;
    const fractionStr = fraction.toString().padStart(Number(SCALE), "0");
    return `${negative ? "-" : ""}${whole.toString()}.${fractionStr}`;
};

export const computePurchaseRequestLineTotal = (quantity: string | number, estimatedUnitPrice: string | number): string => {
    const q = toScaled(quantity);
    const p = toScaled(estimatedUnitPrice);
    return fromScaled((q * p) / DECIMAL_FACTOR);
};

export const computePurchaseOrderLineTotal = (params: { quantity: string | number; unitPrice: string | number; discountPercent?: string | number; taxPercent?: string | number }): string => {
    const q = toScaled(params.quantity);
    const p = toScaled(params.unitPrice);
    const discount = toScaled(params.discountPercent ?? 0);
    const tax = toScaled(params.taxPercent ?? 0);
    const gross = (q * p) / DECIMAL_FACTOR;
    const discountAmount = (gross * discount) / (PERCENT_FACTOR * DECIMAL_FACTOR);
    const net = gross - discountAmount;
    const taxAmount = (net * tax) / (PERCENT_FACTOR * DECIMAL_FACTOR);
    return fromScaled(net + taxAmount);
};

export const sumLineTotals = (lineTotals: Array<string | number>): string => {
    const total = lineTotals.reduce<bigint>((acc, value) => acc + toScaled(value), 0n);
    return fromScaled(total);
};

export const formatDecimal = (value: string | number | null | undefined, scale: number = 4): string => {
    if (value === null || value === undefined || value === "") {
        return (0).toFixed(scale);
    }
    const numeric = Number(value);
    return Number.isFinite(numeric) ? numeric.toFixed(scale) : (0).toFixed(scale);
};