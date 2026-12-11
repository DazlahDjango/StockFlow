// frontend/src/types/sales/report.types.ts

export interface SalesSummary {
    order_count: number;
    total_amount: string;
    total_discount: string;
    total_tax: string;
    total_quantity: string;
    start_date: string | null;
    end_date: string | null;
}

export interface SalesByDayRow {
    day: string;
    order_count: number;
    total_amount: string;
}

export interface SalesByMonthRow {
    month: string;
    order_count: number;
    total_amount: string;
}

export interface SalesByCustomerRow {
    customer_id: string | null;
    customer_name: string;
    order_count: number;
    total_amount: string;
}

export interface SalesByProductRow {
    sku: string;
    product_name: string;
    line_count: number;
    total_quantity: string;
    total_amount: string;
}

export interface DispatchSummary {
    total: number;
    delivered: number;
    in_transit: number;
    failed: number;
    total_quantity: string;
}

export interface ReturnSummary {
    total: number;
    completed: number;
    restocked: number;
    written_off: number;
    total_quantity: string;
    total_refund: string;
}

export interface CustomerValueRow {
    customer_id: string | null;
    customer_name: string;
    order_count: number;
    total_amount: string;
    avg_order_value: string;
}

export interface AgingReport {
    current: string;
    "30": string;
    "60": string;
    "90": string;
    "90_plus": string;
}

export interface TopCustomerRow {
    customer_id: string;
    customer_number: string;
    name: string;
    order_count: number;
    total_order_value: string;
}

export interface ReportFilters {
    start_date?: string;
    end_date?: string;
    limit?: number;
}