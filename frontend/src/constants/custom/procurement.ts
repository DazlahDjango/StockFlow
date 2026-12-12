import type {
    ApprovalDecision,
    ApprovalStatus,
    ApprovalTargetType,
    GoodsReceiptStatus,
    ProcurementPriority,
    PurchaseOrderStatus,
    PurchaseRequestStatus,
    ReceiptLineStatus,
    SequenceResetPolicy,
    SequenceScope,
    SupplierOrderReferenceStatus,
} from "../../types/procurement";

export const PURCHASE_REQUEST_STATUS_LABELS: Record<PurchaseRequestStatus, string> = {
    draft: "Draft",
    submitted: "Submitted",
    approved: "Approved",
    rejected: "Rejected",
    cancelled: "Cancelled",
    converted: "Converted",
    closed: "Closed",
};

export const PURCHASE_ORDER_STATUS_LABELS: Record<PurchaseOrderStatus, string> = {
    draft: "Draft",
    submitted: "Submitted",
    pending_approval: "Pending Approval",
    approved: "Approved",
    rejected: "Rejected",
    partially_received: "Partially Received",
    fully_received: "Fully Received",
    closed: "Closed",
    cancelled: "Cancelled",
};

export const GOODS_RECEIPT_STATUS_LABELS: Record<GoodsReceiptStatus, string> = {
    draft: "Draft",
    posted: "Posted",
    partially_posted: "Partially Posted",
    cancelled: "Cancelled",
    reversed: "Reversed",
};

export const RECEIPT_LINE_STATUS_LABELS: Record<ReceiptLineStatus, string> = {
    draft: "Draft",
    posted: "Posted",
    cancelled: "Cancelled",
    reversed: "Reversed",
};

export const APPROVAL_STATUS_LABELS: Record<ApprovalStatus, string> = {
    pending: "Pending",
    approved: "Approved",
    rejected: "Rejected",
    escalated: "Escalated",
    withdrawn: "Withdrawn",
    expired: "Expired",
};

export const APPROVAL_DECISION_LABELS: Record<ApprovalDecision, string> = {
    approve: "Approve",
    reject: "Reject",
    escalate: "Escalate",
    withdraw: "Withdraw",
};

export const APPROVAL_TARGET_TYPE_LABELS: Record<ApprovalTargetType, string> = {
    purchase_request: "Purchase Request",
    purchase_order: "Purchase Order",
};

export const SUPPLIER_REFERENCE_STATUS_LABELS: Record<SupplierOrderReferenceStatus, string> = {
    active: "Active",
    fulfilled: "Fulfilled",
    cancelled: "Cancelled",
};

export const SEQUENCE_SCOPE_LABELS: Record<SequenceScope, string> = {
    purchase_request: "Purchase Request",
    purchase_order: "Purchase Order",
    goods_receipt: "Goods Receipt",
};

export const SEQUENCE_RESET_POLICY_LABELS: Record<SequenceResetPolicy, string> = {
    never: "Never",
    yearly: "Yearly",
    monthly: "Monthly",
    daily: "Daily",
};

export const PROCUREMENT_PRIORITY_LABELS: Record<ProcurementPriority, string> = {
    low: "Low",
    normal: "Normal",
    high: "High",
    urgent: "Urgent",
};

export const PROCUREMENT_STORAGE_KEYS = {
    viewMode: "procurement.viewMode",
    activeWarehouseId: "procurement.activeWarehouseId",
    activeSupplierId: "procurement.activeSupplierId",
} as const;

export const PROCUREMENT_STATUS_TONE: Record<string, "neutral" | "info" | "success" | "warning" | "danger"> = {
    draft: "neutral",
    submitted: "info",
    pending_approval: "warning",
    approved: "info",
    rejected: "danger",
    partially_received: "warning",
    fully_received: "success",
    partially_posted: "warning",
    posted: "success",
    closed: "success",
    cancelled: "danger",
    converted: "success",
    reversed: "danger",
    pending: "warning",
    escalated: "info",
    withdrawn: "neutral",
    expired: "danger",
    active: "info",
    fulfilled: "success",
};

export const PROCUREMENT_PRIORITY_TONE: Record<ProcurementPriority, "neutral" | "info" | "warning" | "danger"> = {
    low: "neutral",
    normal: "info",
    high: "warning",
    urgent: "danger",
};

export const PROCUREMENT_DEFAULT_PAGE_SIZE = 25;
export const PROCUREMENT_MAX_PAGE_SIZE = 100;

export const PROCUREMENT_ALLOWED_PAGE_SIZES = [10, 25, 50, 100] as const;

export const PROCUREMENT_REFERENCE_MAX_LENGTH = 64;
export const PROCUREMENT_NOTE_MAX_LENGTH = 4000;
export const PROCUREMENT_REASON_MAX_LENGTH = 2000;
export const PROCUREMENT_APPROVAL_NOTE_MAX_LENGTH = 2000;
export const PROCUREMENT_SEARCH_DEBOUNCE_MS = 300;

export const PROCUREMENT_DATE_FORMAT = "yyyy-MM-dd";
export const PROCUREMENT_DATETIME_FORMAT = "yyyy-MM-dd HH:mm";

export const PROCUREMENT_DECIMAL_SCALE = 4;
export const PROCUREMENT_LINE_TOTAL_SCALE = 4;
export const PROCUREMENT_ORDER_TOTAL_SCALE = 4;

export const PROCUREMENT_EXPORT_MIME = "text/csv";

export const PURCHASE_REQUEST_ALLOWED_TRANSITIONS: Record<PurchaseRequestStatus, PurchaseRequestStatus[]> = {
    draft: ["submitted", "cancelled"],
    submitted: ["approved", "rejected", "cancelled"],
    approved: ["converted", "closed", "cancelled"],
    rejected: [],
    converted: ["closed"],
    closed: [],
    cancelled: [],
};

export const PURCHASE_ORDER_ALLOWED_TRANSITIONS: Record<PurchaseOrderStatus, PurchaseOrderStatus[]> = {
    draft: ["pending_approval", "cancelled"],
    submitted: ["pending_approval", "approved", "rejected", "cancelled"],
    pending_approval: ["approved", "rejected", "cancelled"],
    approved: ["partially_received", "fully_received", "closed", "cancelled"],
    rejected: [],
    partially_received: ["fully_received", "closed", "cancelled"],
    fully_received: ["closed"],
    closed: [],
    cancelled: [],
};

export const GOODS_RECEIPT_ALLOWED_TRANSITIONS: Record<GoodsReceiptStatus, GoodsReceiptStatus[]> = {
    draft: ["posted", "partially_posted", "cancelled"],
    partially_posted: ["posted", "cancelled", "reversed"],
    posted: ["reversed"],
    cancelled: [],
    reversed: [],
};

export const APPROVAL_ALLOWED_TRANSITIONS: Record<ApprovalStatus, ApprovalStatus[]> = {
    pending: ["approved", "rejected", "escalated", "withdrawn", "expired"],
    approved: [],
    rejected: [],
    escalated: [],
    withdrawn: [],
    expired: [],
};

export const SUPPLIER_REFERENCE_ALLOWED_TRANSITIONS: Record<SupplierOrderReferenceStatus, SupplierOrderReferenceStatus[]> = {
    active: ["fulfilled", "cancelled"],
    fulfilled: [],
    cancelled: [],
};