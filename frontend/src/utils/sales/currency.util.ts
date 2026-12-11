// frontend/src/utils/sales/currency.util.ts

const DEFAULT_LOCALE = "en-KE";
const DEFAULT_CURRENCY = "KES";

export const parseMoney = (value: string | number | null | undefined): number => {
    if (value === null || value === undefined || value === "") return 0;
    const parsed = typeof value === "number" ? value : Number.parseFloat(String(value));
    return Number.isFinite(parsed) ? parsed : 0;
};

export const formatMoney = (value: string | number | null | undefined, currency: string = DEFAULT_CURRENCY, locale: string = DEFAULT_LOCALE): string => {
    const amount = parseMoney(value);
    try {
        return new Intl.NumberFormat(locale, { style: "currency", currency, minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(amount);
    } catch {
        return `${currency} ${amount.toFixed(2)}`;
    }
};

export const roundMoney = (value: string | number | null | undefined): string => {
    const amount = parseMoney(value);
    return amount.toFixed(2);
};

export const addMoney = (...values: Array<string | number | null | undefined>): string => {
    const sum = values.reduce<number>((acc, value) => acc + parseMoney(value), 0);
    return sum.toFixed(2);
};

export const subtractMoney = (a: string | number | null | undefined, b: string | number | null | undefined): string => {
    return (parseMoney(a) - parseMoney(b)).toFixed(2);
};

export const multiplyMoney = (value: string | number | null | undefined, factor: string | number | null | undefined): string => {
    return (parseMoney(value) * parseMoney(factor)).toFixed(2);
};

export const isZeroMoney = (value: string | number | null | undefined): boolean => {
    return Math.abs(parseMoney(value)) < 0.005;
};

export const isNegativeMoney = (value: string | number | null | undefined): boolean => {
    return parseMoney(value) < 0;
};

export const clampMoneyNonNegative = (value: string | number | null | undefined): string => {
    const amount = parseMoney(value);
    return (amount < 0 ? 0 : amount).toFixed(2);
};