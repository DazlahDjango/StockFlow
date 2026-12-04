export const formatCapacityNumber = (value: string | number | null | undefined): string => {
    if (value === null || value === undefined) return "0";
    const num = typeof value === "string" ? parseFloat(value) : value;
    if (isNaN(num)) return "0";
    return num % 1 === 0 ? num.toString() : num.toFixed(4);
};

export const calculateUtilization = (used: string | number, capacity: string | number): number => {
    const u = typeof used === "string" ? parseFloat(used) : used;
    const c = typeof capacity === "string" ? parseFloat(capacity) : capacity;
    if (isNaN(u) || isNaN(c) || c <= 0) return 0;
    return (u / c) * 100;
};

export const getCapacityStatusColor = (utilizationRatio: number): string => {
    const pct = utilizationRatio * 100;
    if (pct >= 90) return "var(--sf-color-danger)";
    if (pct >= 75) return "var(--sf-color-warning)";
    return "var(--sf-color-success)";
};