// frontend/src/utils/sales/status.util.ts

import type { CustomerStatus, CustomerTier, CustomerType } from "../../types/sales/customer.types";
import type { SalesOrderStatus, SalesOrderPriority, SalesOrderLineStatus, SalesOrderApprovalStatus } from "../../types/sales/order.types";
import type { ReservationStatus } from "../../types/sales/reservation.types";
import type { FulfilmentStatus } from "../../types/sales/fulfilment.types";
import type { DispatchStatus } from "../../types/sales/dispatch.types";
import type { ReturnStatus, ReturnDisposition } from "../../types/sales/return.types";

export type StatusTone = "neutral" | "info" | "success" | "warning" | "danger";

export interface StatusDescriptor {
    label: string;
    tone: StatusTone;
}

const ORDER_STATUS_MAP: Record<SalesOrderStatus, StatusDescriptor> = {
    draft: { label: "Draft", tone: "neutral" },
    pending_approval: { label: "Pending Approval", tone: "warning" },
    approved: { label: "Approved", tone: "info" },
    confirmed: { label: "Confirmed", tone: "info" },
    partially_reserved: { label: "Partially Reserved", tone: "warning" },
    reserved: { label: "Reserved", tone: "info" },
    partially_fulfilled: { label: "Partially Fulfilled", tone: "warning" },
    fulfilled: { label: "Fulfilled", tone: "info" },
    partially_dispatched: { label: "Partially Dispatched", tone: "warning" },
    dispatched: { label: "Dispatched", tone: "info" },
    completed: { label: "Completed", tone: "success" },
    cancelled: { label: "Cancelled", tone: "danger" },
    returned: { label: "Returned", tone: "warning" },
    partially_returned: { label: "Partially Returned", tone: "warning" },
    on_hold: { label: "On Hold", tone: "warning" },
    expired: { label: "Expired", tone: "danger" },
};

const ORDER_LINE_STATUS_MAP: Record<SalesOrderLineStatus, StatusDescriptor> = {
    pending: { label: "Pending", tone: "neutral" },
    reserved: { label: "Reserved", tone: "info" },
    partially_reserved: { label: "Partially Reserved", tone: "warning" },
    picked: { label: "Picked", tone: "info" },
    packed: { label: "Packed", tone: "info" },
    dispatched: { label: "Dispatched", tone: "success" },
    cancelled: { label: "Cancelled", tone: "danger" },
    returned: { label: "Returned", tone: "warning" },
    backordered: { label: "Backordered", tone: "warning" },
};

const ORDER_PRIORITY_MAP: Record<SalesOrderPriority, StatusDescriptor> = {
    low: { label: "Low", tone: "neutral" },
    normal: { label: "Normal", tone: "info" },
    high: { label: "High", tone: "warning" },
    urgent: { label: "Urgent", tone: "danger" },
};

const ORDER_APPROVAL_MAP: Record<SalesOrderApprovalStatus, StatusDescriptor> = {
    not_required: { label: "Not Required", tone: "neutral" },
    pending: { label: "Pending", tone: "warning" },
    approved: { label: "Approved", tone: "success" },
    rejected: { label: "Rejected", tone: "danger" },
    escalated: { label: "Escalated", tone: "warning" },
};

const CUSTOMER_STATUS_MAP: Record<CustomerStatus, StatusDescriptor> = {
    active: { label: "Active", tone: "success" },
    inactive: { label: "Inactive", tone: "neutral" },
    suspended: { label: "Suspended", tone: "warning" },
    blacklisted: { label: "Blacklisted", tone: "danger" },
    prospect: { label: "Prospect", tone: "info" },
};

const CUSTOMER_TIER_MAP: Record<CustomerTier, StatusDescriptor> = {
    standard: { label: "Standard", tone: "neutral" },
    silver: { label: "Silver", tone: "info" },
    gold: { label: "Gold", tone: "warning" },
    platinum: { label: "Platinum", tone: "info" },
    vip: { label: "VIP", tone: "success" },
};

const CUSTOMER_TYPE_MAP: Record<CustomerType, StatusDescriptor> = {
    individual: { label: "Individual", tone: "neutral" },
    business: { label: "Business", tone: "info" },
    government: { label: "Government", tone: "info" },
    non_profit: { label: "Non-Profit", tone: "neutral" },
};

const RESERVATION_STATUS_MAP: Record<ReservationStatus, StatusDescriptor> = {
    active: { label: "Active", tone: "info" },
    partially_consumed: { label: "Partially Consumed", tone: "warning" },
    consumed: { label: "Consumed", tone: "success" },
    released: { label: "Released", tone: "neutral" },
    expired: { label: "Expired", tone: "danger" },
    cancelled: { label: "Cancelled", tone: "danger" },
};

const FULFILMENT_STATUS_MAP: Record<FulfilmentStatus, StatusDescriptor> = {
    pending: { label: "Pending", tone: "neutral" },
    picking: { label: "Picking", tone: "info" },
    picked: { label: "Picked", tone: "info" },
    packing: { label: "Packing", tone: "info" },
    packed: { label: "Packed", tone: "info" },
    ready_for_dispatch: { label: "Ready for Dispatch", tone: "success" },
    dispatched: { label: "Dispatched", tone: "success" },
    cancelled: { label: "Cancelled", tone: "danger" },
    failed: { label: "Failed", tone: "danger" },
};

const DISPATCH_STATUS_MAP: Record<DispatchStatus, StatusDescriptor> = {
    draft: { label: "Draft", tone: "neutral" },
    ready: { label: "Ready", tone: "info" },
    in_transit: { label: "In Transit", tone: "info" },
    delivered: { label: "Delivered", tone: "success" },
    failed: { label: "Failed", tone: "danger" },
    returned: { label: "Returned", tone: "warning" },
    cancelled: { label: "Cancelled", tone: "danger" },
};

const RETURN_STATUS_MAP: Record<ReturnStatus, StatusDescriptor> = {
    requested: { label: "Requested", tone: "info" },
    pending_approval: { label: "Pending Approval", tone: "warning" },
    approved: { label: "Approved", tone: "info" },
    rejected: { label: "Rejected", tone: "danger" },
    receiving: { label: "Receiving", tone: "info" },
    received: { label: "Received", tone: "info" },
    inspecting: { label: "Inspecting", tone: "warning" },
    restocked: { label: "Restocked", tone: "success" },
    written_off: { label: "Written Off", tone: "danger" },
    completed: { label: "Completed", tone: "success" },
    cancelled: { label: "Cancelled", tone: "danger" },
};

const RETURN_DISPOSITION_MAP: Record<ReturnDisposition, StatusDescriptor> = {
    restock: { label: "Restock", tone: "success" },
    quarantine: { label: "Quarantine", tone: "warning" },
    scrap: { label: "Scrap", tone: "danger" },
    return_to_supplier: { label: "Return to Supplier", tone: "warning" },
    repair: { label: "Repair", tone: "warning" },
    pending_inspection: { label: "Pending Inspection", tone: "neutral" },
};

export const describeOrderStatus = (status: SalesOrderStatus): StatusDescriptor => ORDER_STATUS_MAP[status] ?? { label: status, tone: "neutral" };
export const describeOrderLineStatus = (status: SalesOrderLineStatus): StatusDescriptor => ORDER_LINE_STATUS_MAP[status] ?? { label: status, tone: "neutral" };
export const describeOrderPriority = (priority: SalesOrderPriority): StatusDescriptor => ORDER_PRIORITY_MAP[priority] ?? { label: priority, tone: "neutral" };
export const describeOrderApprovalStatus = (status: SalesOrderApprovalStatus): StatusDescriptor => ORDER_APPROVAL_MAP[status] ?? { label: status, tone: "neutral" };
export const describeCustomerStatus = (status: CustomerStatus): StatusDescriptor => CUSTOMER_STATUS_MAP[status] ?? { label: status, tone: "neutral" };
export const describeCustomerTier = (tier: CustomerTier): StatusDescriptor => CUSTOMER_TIER_MAP[tier] ?? { label: tier, tone: "neutral" };
export const describeCustomerType = (type: CustomerType): StatusDescriptor => CUSTOMER_TYPE_MAP[type] ?? { label: type, tone: "neutral" };
export const describeReservationStatus = (status: ReservationStatus): StatusDescriptor => RESERVATION_STATUS_MAP[status] ?? { label: status, tone: "neutral" };
export const describeFulfilmentStatus = (status: FulfilmentStatus): StatusDescriptor => FULFILMENT_STATUS_MAP[status] ?? { label: status, tone: "neutral" };
export const describeDispatchStatus = (status: DispatchStatus): StatusDescriptor => DISPATCH_STATUS_MAP[status] ?? { label: status, tone: "neutral" };
export const describeReturnStatus = (status: ReturnStatus): StatusDescriptor => RETURN_STATUS_MAP[status] ?? { label: status, tone: "neutral" };
export const describeReturnDisposition = (disposition: ReturnDisposition): StatusDescriptor => RETURN_DISPOSITION_MAP[disposition] ?? { label: disposition, tone: "neutral" };

export const isTerminalOrderStatus = (status: SalesOrderStatus): boolean => ["completed", "cancelled", "returned", "expired"].includes(status);
export const isTerminalReservationStatus = (status: ReservationStatus): boolean => ["consumed", "released", "expired", "cancelled"].includes(status);
export const isTerminalFulfilmentStatus = (status: FulfilmentStatus): boolean => ["dispatched", "cancelled", "failed"].includes(status);
export const isTerminalDispatchStatus = (status: DispatchStatus): boolean => ["delivered", "failed", "returned", "cancelled"].includes(status);
export const isTerminalReturnStatus = (status: ReturnStatus): boolean => ["completed", "cancelled", "rejected", "restocked", "written_off"].includes(status);