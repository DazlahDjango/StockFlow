import {
    APPROVAL_ALLOWED_TRANSITIONS,
    APPROVAL_STATUS_LABELS,
    GOODS_RECEIPT_ALLOWED_TRANSITIONS,
    GOODS_RECEIPT_STATUS_LABELS,
    PROCUREMENT_PRIORITY_LABELS,
    PROCUREMENT_PRIORITY_TONE,
    PROCUREMENT_STATUS_TONE,
    PURCHASE_ORDER_ALLOWED_TRANSITIONS,
    PURCHASE_ORDER_STATUS_LABELS,
    PURCHASE_REQUEST_ALLOWED_TRANSITIONS,
    PURCHASE_REQUEST_STATUS_LABELS,
    RECEIPT_LINE_STATUS_LABELS,
    SEQUENCE_RESET_POLICY_LABELS,
    SEQUENCE_SCOPE_LABELS,
    SUPPLIER_REFERENCE_ALLOWED_TRANSITIONS,
    SUPPLIER_REFERENCE_STATUS_LABELS,
} from "../../constants/custom/procurement";
import type {
    ApprovalStatus,
    GoodsReceiptStatus,
    ProcurementPriority,
    PurchaseOrderStatus,
    PurchaseRequestStatus,
    ReceiptLineStatus,
    SequenceResetPolicy,
    SequenceScope,
    SupplierOrderReferenceStatus,
} from "../../types/procurement";

type Tone = "neutral" | "info" | "success" | "warning" | "danger";

export const purchaseRequestStatusLabel = (status: PurchaseRequestStatus): string => PURCHASE_REQUEST_STATUS_LABELS[status] ?? status;
export const purchaseOrderStatusLabel = (status: PurchaseOrderStatus): string => PURCHASE_ORDER_STATUS_LABELS[status] ?? status;
export const goodsReceiptStatusLabel = (status: GoodsReceiptStatus): string => GOODS_RECEIPT_STATUS_LABELS[status] ?? status;
export const receiptLineStatusLabel = (status: ReceiptLineStatus): string => RECEIPT_LINE_STATUS_LABELS[status] ?? status;
export const approvalStatusLabel = (status: ApprovalStatus): string => APPROVAL_STATUS_LABELS[status] ?? status;
export const supplierReferenceStatusLabel = (status: SupplierOrderReferenceStatus): string => SUPPLIER_REFERENCE_STATUS_LABELS[status] ?? status;
export const sequenceScopeLabel = (scope: SequenceScope): string => SEQUENCE_SCOPE_LABELS[scope] ?? scope;
export const sequenceResetPolicyLabel = (policy: SequenceResetPolicy): string => SEQUENCE_RESET_POLICY_LABELS[policy] ?? policy;
export const procurementPriorityLabel = (priority: ProcurementPriority): string => PROCUREMENT_PRIORITY_LABELS[priority] ?? priority;

export const statusTone = (status: string): Tone => PROCUREMENT_STATUS_TONE[status] ?? "neutral";
export const priorityTone = (priority: ProcurementPriority): Tone => PROCUREMENT_PRIORITY_TONE[priority] ?? "neutral";

export const canTransitionPurchaseRequest = (from: PurchaseRequestStatus, to: PurchaseRequestStatus): boolean => {
    return (PURCHASE_REQUEST_ALLOWED_TRANSITIONS[from] ?? []).includes(to);
};

export const canTransitionPurchaseOrder = (from: PurchaseOrderStatus, to: PurchaseOrderStatus): boolean => {
    return (PURCHASE_ORDER_ALLOWED_TRANSITIONS[from] ?? []).includes(to);
};

export const canTransitionGoodsReceipt = (from: GoodsReceiptStatus, to: GoodsReceiptStatus): boolean => {
    return (GOODS_RECEIPT_ALLOWED_TRANSITIONS[from] ?? []).includes(to);
};

export const canTransitionApproval = (from: ApprovalStatus, to: ApprovalStatus): boolean => {
    return (APPROVAL_ALLOWED_TRANSITIONS[from] ?? []).includes(to);
};

export const canTransitionSupplierReference = (from: SupplierOrderReferenceStatus, to: SupplierOrderReferenceStatus): boolean => {
    return (SUPPLIER_REFERENCE_ALLOWED_TRANSITIONS[from] ?? []).includes(to);
};

export const isTerminalPurchaseRequest = (status: PurchaseRequestStatus): boolean => (PURCHASE_REQUEST_ALLOWED_TRANSITIONS[status] ?? []).length === 0;
export const isTerminalPurchaseOrder = (status: PurchaseOrderStatus): boolean => (PURCHASE_ORDER_ALLOWED_TRANSITIONS[status] ?? []).length === 0;
export const isTerminalGoodsReceipt = (status: GoodsReceiptStatus): boolean => (GOODS_RECEIPT_ALLOWED_TRANSITIONS[status] ?? []).length === 0;
export const isTerminalApproval = (status: ApprovalStatus): boolean => (APPROVAL_ALLOWED_TRANSITIONS[status] ?? []).length === 0;
export const isTerminalSupplierReference = (status: SupplierOrderReferenceStatus): boolean => (SUPPLIER_REFERENCE_ALLOWED_TRANSITIONS[status] ?? []).length === 0;