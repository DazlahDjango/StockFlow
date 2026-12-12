import type { GoodsReceiptStatus, PurchaseOrderLine, PurchaseOrderStatus } from "../../types/procurement";

const toNumber = (value: string | number | null | undefined): number => {
    if (value === null || value === undefined || value === "") {
        return 0;
    }
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : 0;
};

export const computeLineOutstanding = (line: Pick<PurchaseOrderLine, "quantity" | "received_quantity">): number => {
    const outstanding = toNumber(line.quantity) - toNumber(line.received_quantity);
    return outstanding > 0 ? outstanding : 0;
};

export const computeOrderOutstanding = (lines: Array<Pick<PurchaseOrderLine, "quantity" | "received_quantity">>): number => {
    return lines.reduce<number>((acc, line) => acc + computeLineOutstanding(line), 0);
};

export const isLineFullyReceived = (line: Pick<PurchaseOrderLine, "quantity" | "received_quantity">): boolean => {
    return toNumber(line.received_quantity) >= toNumber(line.quantity);
};

export const isLinePartiallyReceived = (line: Pick<PurchaseOrderLine, "quantity" | "received_quantity">): boolean => {
    const received = toNumber(line.received_quantity);
    return received > 0 && received < toNumber(line.quantity);
};

export const deriveOrderStatusFromLines = (currentStatus: PurchaseOrderStatus, lines: Array<Pick<PurchaseOrderLine, "quantity" | "received_quantity">>): PurchaseOrderStatus => {
    if (currentStatus === "cancelled" || currentStatus === "closed" || currentStatus === "rejected") {
        return currentStatus;
    }
    if (lines.length === 0) {
        return currentStatus;
    }
    const total = lines.reduce<number>((acc, line) => acc + toNumber(line.quantity), 0);
    const received = lines.reduce<number>((acc, line) => acc + toNumber(line.received_quantity), 0);
    if (received <= 0) {
        return currentStatus;
    }
    if (received >= total) {
        return "fully_received";
    }
    return "partially_received";
};

export const deriveReceiptStatusFromLines = (currentStatus: GoodsReceiptStatus, lineStatuses: string[]): GoodsReceiptStatus => {
    if (currentStatus === "cancelled" || currentStatus === "reversed") {
        return currentStatus;
    }
    if (lineStatuses.length === 0) {
        return currentStatus;
    }
    const posted = lineStatuses.filter((status) => status === "posted").length;
    if (posted === 0) {
        return "draft";
    }
    if (posted === lineStatuses.length) {
        return "posted";
    }
    return "partially_posted";
};

export const formatOutstanding = (value: number): string => {
    if (!Number.isFinite(value) || value <= 0) {
        return "0.0000";
    }
    return value.toFixed(4);
};