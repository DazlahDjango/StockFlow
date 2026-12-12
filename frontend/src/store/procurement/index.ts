import { combineReducers } from "@reduxjs/toolkit";
import {
    approvalReducer,
    goodsReceiptReducer,
    purchaseOrderReducer,
    purchaseRequestReducer,
    sequenceReducer,
    supplierReferenceReducer,
} from "./slices";

export const procurementReducer = combineReducers({
    purchaseRequests: purchaseRequestReducer,
    purchaseOrders: purchaseOrderReducer,
    goodsReceipts: goodsReceiptReducer,
    approvals: approvalReducer,
    sequences: sequenceReducer,
    supplierReferences: supplierReferenceReducer,
});

export { procurementMiddleware } from "./middleware";
export type { ProcurementState, ProcurementSliceError, ProcurementListState, ProcurementDetailState, ProcurementMutationState } from "./types";
export * from "./slices";
export * from "./selectors";