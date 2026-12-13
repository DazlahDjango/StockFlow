export interface InvariantViolation {
    code: string;
    balance_id: string;
    product_id: string;
    warehouse_id: string;
    expected: string;
    actual: string;
    details?: Record<string, unknown>;
}

export interface ReconciliationReport {
    tenant_id: string;
    total_balances: number;
    violations: InvariantViolation[];
    repairable: boolean;
}