// frontend/src/types/reporting/purchaseOrderSummary.types.ts

export interface PurchaseOrderSummarySegment {
    status: string;
    count: number;
    pct: number;
}

export interface PurchaseOrderSummaryData {
    total: number;
    segments: PurchaseOrderSummarySegment[];
    days: number;
}