import type { ProcurementApiError, ProcurementCancelledError } from "@/services/procurement";
import type {
    Approval,
    ApprovalListItem,
    GoodsReceipt,
    GoodsReceiptListItem,
    PurchaseOrder,
    PurchaseOrderListItem,
    PurchaseRequest,
    PurchaseRequestListItem,
    Sequence,
    SupplierOrderReference,
} from "@/types/procurement";

export interface ProcurementSliceError {
    code: string;
    message: string;
    status: number;
    details: Array<{ field?: string; message: string; code?: string }>;
}

export interface ProcurementListState<T> {
    items: T[];
    page: number;
    pageSize: number;
    totalCount: number;
    totalPages: number;
    next: string | null;
    previous: string | null;
    loading: boolean;
    error: ProcurementSliceError | null;
}

export interface ProcurementDetailState<T> {
    item: T | null;
    loading: boolean;
    error: ProcurementSliceError | null;
}

export interface ProcurementMutationState {
    loading: boolean;
    error: ProcurementSliceError | null;
    lastCompletedAt: string | null;
}

export interface PurchaseRequestState {
    list: ProcurementListState<PurchaseRequestListItem>;
    detail: ProcurementDetailState<PurchaseRequest>;
    mutation: ProcurementMutationState;
}

export interface PurchaseOrderState {
    list: ProcurementListState<PurchaseOrderListItem>;
    detail: ProcurementDetailState<PurchaseOrder>;
    mutation: ProcurementMutationState;
}

export interface GoodsReceiptState {
    list: ProcurementListState<GoodsReceiptListItem>;
    detail: ProcurementDetailState<GoodsReceipt>;
    mutation: ProcurementMutationState;
}

export interface ApprovalState {
    list: ProcurementListState<ApprovalListItem>;
    detail: ProcurementDetailState<Approval>;
    mutation: ProcurementMutationState;
}

export interface SequenceState {
    list: ProcurementListState<Sequence>;
    detail: ProcurementDetailState<Sequence>;
    mutation: ProcurementMutationState;
}

export interface SupplierOrderReferenceState {
    list: ProcurementListState<SupplierOrderReference>;
    detail: ProcurementDetailState<SupplierOrderReference>;
    mutation: ProcurementMutationState;
}

export interface ProcurementState {
    purchaseRequests: PurchaseRequestState;
    purchaseOrders: PurchaseOrderState;
    goodsReceipts: GoodsReceiptState;
    approvals: ApprovalState;
    sequences: SequenceState;
    supplierReferences: SupplierOrderReferenceState;
}

export type ProcurementError = ProcurementApiError | ProcurementCancelledError;