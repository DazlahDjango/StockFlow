// frontend/src/types/reporting/detail.types.ts

export interface MovementHistoryRow {
    id: string;
    product_id: string;
    warehouse_id: string;
    movement_type: string;
    direction: string;
    reference_type: string;
    reference_id: string | null;
    reason_id: string | null;
    quantity: string;
    occurred_at: string;
}

export interface MovementSummaryData {
    movements: Record<string, unknown>;
    by_type: Array<Record<string, unknown>>;
    by_direction: Array<Record<string, unknown>>;
    by_reference_type: Array<Record<string, unknown>>;
    by_reason: Array<Record<string, unknown>>;
    volume_by_day: Array<Record<string, unknown>>;
    volume_by_warehouse: Array<Record<string, unknown>>;
}

export interface SalesSummaryData {
    orders: Record<string, unknown>;
    approvals: Record<string, unknown>;
    cancellations: Record<string, unknown>;
    reservations: Record<string, unknown>;
    fulfilments: Record<string, unknown>;
    dispatches: Record<string, unknown>;
    returns: Record<string, unknown>;
    customers: Record<string, unknown>;
}

export interface SalesPipelineData {
    orders_by_status: Array<Record<string, unknown>>;
    fulfilments_by_status: Array<Record<string, unknown>>;
    dispatches_by_status: Array<Record<string, unknown>>;
    returns_by_status: Array<Record<string, unknown>>;
    reservations_by_status: Array<Record<string, unknown>>;
}

export interface SupplierSummaryData {
    suppliers: Record<string, unknown>;
    documents: Record<string, unknown>;
    quotas: Record<string, unknown>;
    audit: Record<string, unknown>;
    lifecycle: Array<Record<string, unknown>>;
}

export interface SupplierPerformanceData {
    lead_time: Array<Record<string, unknown>>;
    fulfillment_rate: Record<string, unknown>;
    performance: Array<Record<string, unknown>>;
    references: Record<string, unknown>;
}

export interface MovementHistoryParams {
    product_id?: number;
    warehouse_id?: number;
    movement_type?: string;
    direction?: string;
    reference_type?: string;
    reason_id?: number;
    days?: number;
}

export interface MovementSummaryParams {
    days?: number;
}

export interface SalesSummaryParams {
    days?: number;
}

export interface SupplierPerformanceParams {
    days?: number;
    limit?: number;
}