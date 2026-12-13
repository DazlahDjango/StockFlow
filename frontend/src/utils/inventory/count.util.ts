import type { StockCount, VarianceReport } from "../../types/inventory";

export const canSubmitCount = (count: StockCount): boolean => count.status === "open";
export const canReviewCount = (count: StockCount): boolean => count.status === "submitted";
export const canPostCount = (count: StockCount): boolean => count.status === "reviewed";
export const canCancelCount = (count: StockCount): boolean => !["posted", "cancelled"].includes(count.status);

export const formatVariance = (variance: string): string => {
    const value = parseFloat(variance);
    if (value > 0) return `+${value}`;
    return `${value}`;
};

export const hasSignificantVariance = (report: VarianceReport): boolean => report.has_variance;