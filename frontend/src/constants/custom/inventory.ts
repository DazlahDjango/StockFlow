export const INVENTORY_ROUTES = {
    DASHBOARD: "dashboard",
    MOVEMENTS: "movements",
    BALANCES: "balances",
    RESERVATIONS: "reservations",
    TRANSFERS: "transfers",
    ADJUSTMENTS: "adjustments",
    COUNTS: "counts",
    REASONS: "reasons",
    RECONCILIATION: "reconciliation",
} as const;

export const MOVEMENT_TYPE_OPTIONS = [
    { value: "receipt", label: "Receipt" },
    { value: "issue", label: "Issue" },
    { value: "transfer_out", label: "Transfer Out" },
    { value: "transfer_in", label: "Transfer In" },
    { value: "adjustment_in", label: "Adjustment In" },
    { value: "adjustment_out", label: "Adjustment Out" },
    { value: "count_variance", label: "Count Variance" },
    { value: "return_in", label: "Return In" },
    { value: "return_out", label: "Return Out" },
    { value: "reversal", label: "Reversal" },
] as const;

export const MOVEMENT_DIRECTION_OPTIONS = [
    { value: "in", label: "Inbound" },
    { value: "out", label: "Outbound" },
    { value: "neutral", label: "Neutral" },
] as const;

export const REFERENCE_TYPE_OPTIONS = [
    { value: "purchase_order", label: "Purchase Order" },
    { value: "goods_receipt", label: "Goods Receipt" },
    { value: "sales_order", label: "Sales Order" },
    { value: "transfer", label: "Transfer" },
    { value: "adjustment", label: "Adjustment" },
    { value: "count", label: "Stock Count" },
    { value: "return", label: "Return" },
    { value: "reversal", label: "Reversal" },
    { value: "manual", label: "Manual" },
] as const;

export const TRANSFER_STATUS_OPTIONS = [
    { value: "draft", label: "Draft" },
    { value: "pending", label: "Pending" },
    { value: "approved", label: "Approved" },
    { value: "in_transit", label: "In Transit" },
    { value: "completed", label: "Completed" },
    { value: "cancelled", label: "Cancelled" },
] as const;

export const ADJUSTMENT_STATUS_OPTIONS = [
    { value: "draft", label: "Draft" },
    { value: "pending_approval", label: "Pending Approval" },
    { value: "approved", label: "Approved" },
    { value: "posted", label: "Posted" },
    { value: "rejected", label: "Rejected" },
    { value: "cancelled", label: "Cancelled" },
] as const;

export const COUNT_STATUS_OPTIONS = [
    { value: "open", label: "Open" },
    { value: "submitted", label: "Submitted" },
    { value: "reviewed", label: "Reviewed" },
    { value: "posted", label: "Posted" },
    { value: "cancelled", label: "Cancelled" },
] as const;

export const RESERVATION_STATUS_OPTIONS = [
    { value: "active", label: "Active" },
    { value: "committed", label: "Committed" },
    { value: "released", label: "Released" },
    { value: "expired", label: "Expired" },
] as const;

export const IDEMPOTENCY_HEADER = "Idempotency-Key";

export const INVENTORY_STORAGE_KEYS = {
    viewMode: "inventory.viewMode",
    activeWarehouseId: "inventory.activeWarehouseId",
} as const;