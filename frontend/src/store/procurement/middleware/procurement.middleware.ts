import type { Middleware } from "@reduxjs/toolkit";
import {
    fetchApprovalsThunk,
    fetchGoodsReceiptsThunk,
    fetchPurchaseOrdersThunk,
    fetchPurchaseRequestsThunk,
    fetchSequencesThunk,
    fetchSupplierReferencesThunk,
} from "../slices";
import {
    fetchApprovalDetailThunk,
    fetchGoodsReceiptDetailThunk,
    fetchPurchaseOrderDetailThunk,
    fetchPurchaseRequestDetailThunk,
    fetchSequenceDetailThunk,
    fetchSupplierReferenceDetailThunk,
} from "../slices";
import type { ProcurementSliceError } from "../types";

const isUnauthorized = (payload: unknown): boolean => {
    if (!payload || typeof payload !== "object") {
        return false;
    }
    const candidate = payload as ProcurementSliceError;
    return candidate.status === 401;
};

const isForbidden = (payload: unknown): boolean => {
    if (!payload || typeof payload !== "object") {
        return false;
    }
    const candidate = payload as ProcurementSliceError;
    return candidate.status === 403;
};

const isIntegrationFailure = (payload: unknown): boolean => {
    if (!payload || typeof payload !== "object") {
        return false;
    }
    const candidate = payload as ProcurementSliceError;
    return candidate.status === 502 || candidate.status === 503 || candidate.status === 504;
};

const toEventDetail = (payload: unknown, actionType: string): Record<string, unknown> => {
    if (payload && typeof payload === "object" && "code" in payload && "message" in payload) {
        return { code: (payload as ProcurementSliceError).code, message: (payload as ProcurementSliceError).message, status: (payload as ProcurementSliceError).status, actionType };
    }
    return { code: "procurement_unknown_error", message: "An unexpected procurement error occurred.", status: 0, actionType };
};

const dispatchEvent = (name: string, detail: Record<string, unknown>): void => {
    if (typeof window === "undefined" || typeof window.dispatchEvent !== "function") {
        return;
    }
    try {
        window.dispatchEvent(new CustomEvent(name, { detail }));
    } catch {
        // no-op
    }
};

const listThunks = new Set<string>([
    fetchPurchaseRequestsThunk.typePrefix,
    fetchPurchaseOrdersThunk.typePrefix,
    fetchGoodsReceiptsThunk.typePrefix,
    fetchApprovalsThunk.typePrefix,
    fetchSequencesThunk.typePrefix,
    fetchSupplierReferencesThunk.typePrefix,
]);

const detailThunks = new Set<string>([
    fetchPurchaseRequestDetailThunk.typePrefix,
    fetchPurchaseOrderDetailThunk.typePrefix,
    fetchGoodsReceiptDetailThunk.typePrefix,
    fetchApprovalDetailThunk.typePrefix,
    fetchSequenceDetailThunk.typePrefix,
    fetchSupplierReferenceDetailThunk.typePrefix,
]);

const isProcurementAction = (type: string): boolean => type.startsWith("procurement/");

const isProcurementListRejected = (type: string): boolean => {
    for (const prefix of listThunks) {
        if (type.startsWith(prefix) && type.endsWith("/rejected")) {
            return true;
        }
    }
    return false;
};

const isProcurementDetailRejected = (type: string): boolean => {
    for (const prefix of detailThunks) {
        if (type.startsWith(prefix) && type.endsWith("/rejected")) {
            return true;
        }
    }
    return false;
};

export const procurementMiddleware: Middleware = () => (next) => (action) => {
    if (!action || typeof action !== "object" || !("type" in action) || typeof (action as { type: string }).type !== "string") {
        return next(action);
    }
    const typedAction = action as { type: string; payload?: unknown; error?: unknown };
    if (!isProcurementAction(typedAction.type)) {
        return next(action);
    }
    const isRejected = typedAction.type.endsWith("/rejected");
    const isFulfilled = typedAction.type.endsWith("/fulfilled");
    if (!isRejected) {
        if (isFulfilled && isProcurementListRejected(typedAction.type.replace("/fulfilled", "/rejected"))) {
            dispatchEvent("procurement:mutation-completed", { actionType: typedAction.type });
        }
        return next(action);
    }
    const error = typedAction.payload;
    if (isUnauthorized(error)) {
        dispatchEvent("procurement:unauthorized", toEventDetail(error, typedAction.type));
    } else if (isForbidden(error)) {
        dispatchEvent("procurement:forbidden", toEventDetail(error, typedAction.type));
    } else if (isIntegrationFailure(error)) {
        dispatchEvent("procurement:integration-failure", toEventDetail(error, typedAction.type));
    } else {
        dispatchEvent("procurement:error", toEventDetail(error, typedAction.type));
    }
    if (isProcurementListRejected(typedAction.type) || isProcurementDetailRejected(typedAction.type)) {
        dispatchEvent("procurement:fetch-failed", toEventDetail(error, typedAction.type));
    }
    return next(action);
};