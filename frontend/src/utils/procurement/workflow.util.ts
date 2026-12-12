import type { ApprovalStatus, GoodsReceiptStatus, PurchaseOrderStatus, PurchaseRequestStatus, SupplierOrderReferenceStatus } from "../../types/procurement";
import { canTransitionGoodsReceipt, canTransitionPurchaseOrder, canTransitionPurchaseRequest, canTransitionSupplierReference } from "./status.util";

export interface WorkflowActions {
    canEdit: boolean;
    canDelete: boolean;
    canSubmit: boolean;
    canApprove: boolean;
    canReject: boolean;
    canCancel: boolean;
    canClose: boolean;
    canConvert: boolean;
    canPost: boolean;
    canReverse: boolean;
    canReset: boolean;
    canToggleActive: boolean;
    canFulfill: boolean;
}

const emptyActions = (): WorkflowActions => ({
    canEdit: false,
    canDelete: false,
    canSubmit: false,
    canApprove: false,
    canReject: false,
    canCancel: false,
    canClose: false,
    canConvert: false,
    canPost: false,
    canReverse: false,
    canReset: false,
    canToggleActive: false,
    canFulfill: false,
});

export const purchaseRequestActions = (status: PurchaseRequestStatus): WorkflowActions => {
    const actions = emptyActions();
    actions.canEdit = status === "draft";
    actions.canDelete = status === "draft";
    actions.canSubmit = status === "draft";
    actions.canApprove = canTransitionPurchaseRequest(status, "approved");
    actions.canReject = canTransitionPurchaseRequest(status, "rejected");
    actions.canCancel = canTransitionPurchaseRequest(status, "cancelled");
    actions.canConvert = status === "approved";
    return actions;
};

export const purchaseOrderActions = (status: PurchaseOrderStatus): WorkflowActions => {
    const actions = emptyActions();
    actions.canEdit = status === "draft";
    actions.canDelete = status === "draft";
    actions.canSubmit = status === "draft";
    actions.canApprove = canTransitionPurchaseOrder(status, "approved");
    actions.canReject = canTransitionPurchaseOrder(status, "rejected");
    actions.canCancel = canTransitionPurchaseOrder(status, "cancelled");
    actions.canClose = canTransitionPurchaseOrder(status, "closed");
    return actions;
};

export const goodsReceiptActions = (status: GoodsReceiptStatus): WorkflowActions => {
    const actions = emptyActions();
    actions.canEdit = status === "draft";
    actions.canDelete = status === "draft";
    actions.canPost = status === "draft" || status === "partially_posted";
    actions.canCancel = canTransitionGoodsReceipt(status, "cancelled");
    actions.canReverse = canTransitionGoodsReceipt(status, "reversed");
    return actions;
};

export const supplierReferenceActions = (status: SupplierOrderReferenceStatus): WorkflowActions => {
    const actions = emptyActions();
    actions.canEdit = status === "active";
    actions.canDelete = true;
    actions.canFulfill = canTransitionSupplierReference(status, "fulfilled");
    return actions;
};

export const approvalActionLabel = (status: ApprovalStatus): string => {
    if (status === "pending") {
        return "Awaiting decision";
    }
    if (status === "approved") {
        return "Approved";
    }
    if (status === "rejected") {
        return "Rejected";
    }
    if (status === "escalated") {
        return "Escalated";
    }
    if (status === "withdrawn") {
        return "Withdrawn";
    }
    return "Expired";
};

export const nextStepForPurchaseRequest = (status: PurchaseRequestStatus): string => {
    if (status === "draft") {
        return "Submit for approval";
    }
    if (status === "submitted") {
        return "Awaiting review";
    }
    if (status === "approved") {
        return "Convert to purchase order";
    }
    if (status === "converted") {
        return "Track the resulting order";
    }
    return "No further action";
};

export const nextStepForPurchaseOrder = (status: PurchaseOrderStatus): string => {
    if (status === "draft") {
        return "Submit for approval";
    }
    if (status === "submitted" || status === "pending_approval") {
        return "Awaiting approval";
    }
    if (status === "approved") {
        return "Record goods receipt";
    }
    if (status === "partially_received") {
        return "Continue receiving";
    }
    if (status === "fully_received") {
        return "Close the order";
    }
    return "No further action";
};

export const nextStepForGoodsReceipt = (status: GoodsReceiptStatus): string => {
    if (status === "draft") {
        return "Post to inventory";
    }
    if (status === "partially_posted") {
        return "Post remaining lines";
    }
    if (status === "posted") {
        return "Reconciled";
    }
    return "No further action";
};