// frontend/src/types/sales/approval.types.ts

import type { SalesOrder, SalesOrderApprovalStatus, SalesOrderStatus } from "./order.types";

export type SalesOrderApprovalAction = "approve" | "reject" | "escalate" | "withdraw" | "submit";

export interface SalesOrderApprovalDecisionPayload {
    action: SalesOrderApprovalAction;
    notes?: string;
    reason?: string;
}

export interface SalesOrderApprovalDecisionResponse {
    order: SalesOrder;
    previous_status: SalesOrderStatus;
    new_status: SalesOrderStatus;
    previous_approval_status: SalesOrderApprovalStatus;
    new_approval_status: SalesOrderApprovalStatus;
}

export interface SalesOrderPendingApprovalListResponse {
    count: number;
    results: SalesOrder[];
}