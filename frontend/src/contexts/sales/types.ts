// frontend/src/contexts/sales/types.ts

export type SalesViewMode = "grid" | "table";

export type SalesOrderTab =
    | "all"
    | "open"
    | "pending_approval"
    | "on_hold"
    | "completed"
    | "cancelled";