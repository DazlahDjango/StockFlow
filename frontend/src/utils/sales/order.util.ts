// frontend/src/utils/sales/order.util.ts

import type { SalesOrderStatus, SalesOrder, SalesOrderLine } from "../../types/sales/order.types";
import { isTerminalOrderStatus } from "./status.util";
import { parseMoney } from "./currency.util";

const ALLOWED_TRANSITIONS: Record<SalesOrderStatus, SalesOrderStatus[]> = {
    draft: ["pending_approval", "confirmed", "cancelled", "on_hold"],
    pending_approval: ["approved", "cancelled", "draft", "on_hold"],
    approved: ["confirmed", "cancelled", "on_hold"],
    confirmed: ["partially_reserved", "reserved", "cancelled", "on_hold", "expired"],
    partially_reserved: ["reserved", "partially_fulfilled", "cancelled", "on_hold", "expired"],
    reserved: ["partially_fulfilled", "fulfilled", "partially_dispatched", "cancelled", "on_hold", "expired"],
    partially_fulfilled: ["fulfilled", "partially_dispatched", "cancelled", "on_hold"],
    fulfilled: ["partially_dispatched", "dispatched", "cancelled"],
    partially_dispatched: ["dispatched", "completed"],
    dispatched: ["completed", "partially_returned", "returned"],
    completed: ["partially_returned", "returned"],
    partially_returned: ["returned"],
    on_hold: ["draft", "pending_approval", "approved", "confirmed", "cancelled"],
    cancelled: [],
    returned: [],
    expired: [],
};

export const getAllowedTransitions = (status: SalesOrderStatus): SalesOrderStatus[] => ALLOWED_TRANSITIONS[status] ?? [];

export const canTransition = (from: SalesOrderStatus, to: SalesOrderStatus): boolean => getAllowedTransitions(from).includes(to);

export const canCancelOrder = (order: SalesOrder): boolean => !isTerminalOrderStatus(order.status) && order.status !== "cancelled";

export const canHoldOrder = (order: SalesOrder): boolean => ["draft", "pending_approval", "approved", "confirmed", "partially_reserved", "reserved", "partially_fulfilled"].includes(order.status);

export const canReleaseOrder = (order: SalesOrder): boolean => order.status === "on_hold";

export const canConfirmOrder = (order: SalesOrder): boolean => ["draft", "approved"].includes(order.status);

export const canApproveOrder = (order: SalesOrder): boolean => order.status === "pending_approval" && order.approval_status === "pending";

export const canRejectOrder = (order: SalesOrder): boolean => order.status === "pending_approval" && order.approval_status === "pending";

export const canSubmitForApproval = (order: SalesOrder): boolean => order.status === "draft";

export const isOrderEditable = (order: SalesOrder): boolean => ["draft", "on_hold"].includes(order.status);

export const isOrderLineEditable = (line: SalesOrderLine): boolean => ["pending", "backordered"].includes(line.status);

export const orderHasBalanceDue = (order: SalesOrder): boolean => parseMoney(order.balance_due) > 0;

export const orderIsOverdue = (order: SalesOrder, now: Date = new Date()): boolean => {
    if (!order.expected_dispatch_at || isTerminalOrderStatus(order.status)) return false;
    return new Date(order.expected_dispatch_at).getTime() < now.getTime();
};

export const orderIsExpiringSoon = (order: SalesOrder, withinHours: number = 24, now: Date = new Date()): boolean => {
    if (!order.expires_at || isTerminalOrderStatus(order.status)) return false;
    const expiry = new Date(order.expires_at).getTime();
    const threshold = now.getTime() + withinHours * 60 * 60 * 1000;
    return expiry > now.getTime() && expiry <= threshold;
};

export const orderProgress = (order: SalesOrder): number => {
    const ordered = parseMoney(order.total_ordered_quantity);
    if (ordered <= 0) return 0;
    const dispatched = parseMoney(order.total_dispatched_quantity);
    return Math.min(100, Math.max(0, (dispatched / ordered) * 100));
};

export const summarizeOrderCounts = (orders: SalesOrder[]): Record<string, number> => {
    const counts: Record<string, number> = {};
    for (const order of orders) {
        counts[order.status] = (counts[order.status] ?? 0) + 1;
    }
    return counts;
};