// frontend/src/utils/sales/return.util.ts

import type { ReturnOrder, ReturnOrderLine, ReturnReason, ReturnDisposition } from "../../types/sales/return.types";
import { isTerminalReturnStatus } from "./status.util";
import { parseQuantity, subtractQuantity } from "./quantity.util";
import { parseMoney } from "./currency.util";

export const computeReturnableQuantity = (dispatchedQuantity: string, alreadyReturnedQuantity: string): string => {
    return subtractQuantity(dispatchedQuantity ?? 0, alreadyReturnedQuantity ?? 0);
};

export const canReturnLine = (line: ReturnOrderLine): boolean => parseQuantity(line.quantity_returned) > 0 && line.disposition === "pending_inspection";

export const isReturnEditable = (returnOrder: ReturnOrder): boolean => ["requested", "pending_approval"].includes(returnOrder.status);

export const canApproveReturn = (returnOrder: ReturnOrder): boolean => ["requested", "pending_approval"].includes(returnOrder.status);

export const canRejectReturn = (returnOrder: ReturnOrder): boolean => ["requested", "pending_approval"].includes(returnOrder.status);

export const canReceiveReturn = (returnOrder: ReturnOrder): boolean => returnOrder.status === "approved";

export const canRestockReturn = (returnOrder: ReturnOrder): boolean => ["received", "inspecting"].includes(returnOrder.status);

export const canWriteOffReturn = (returnOrder: ReturnOrder): boolean => ["received", "inspecting"].includes(returnOrder.status);

export const canCancelReturn = (returnOrder: ReturnOrder): boolean => !isTerminalReturnStatus(returnOrder.status);

export const canReverseReturn = (returnOrder: ReturnOrder): boolean => !isTerminalReturnStatus(returnOrder.status);

export const isWriteOffDisposition = (disposition: ReturnDisposition): boolean => ["scrap", "quarantine", "return_to_supplier", "repair"].includes(disposition);

export const isRestockDisposition = (disposition: ReturnDisposition): boolean => disposition === "restock";

export const computeReturnRefundBreakdown = (lines: ReturnOrderLine[]): { restock_fee_total: string; refundable_total: string; line_count: number } => {
    let restockFeeTotal = 0;
    let refundableTotal = 0;
    for (const line of lines) {
        const quantity = parseQuantity(line.quantity_returned);
        const unitPrice = parseMoney(line.unit_price);
        const restockFee = parseMoney(line.restock_fee);
        const refundable = Math.max(0, quantity * unitPrice - restockFee);
        restockFeeTotal += restockFee;
        refundableTotal += refundable;
    }
    return { restock_fee_total: restockFeeTotal.toFixed(2), refundable_total: refundableTotal.toFixed(2), line_count: lines.length };
};

export const requiresReasonDetails = (reason: ReturnReason): boolean => reason === "other";

export const defaultDispositionForReason = (reason: ReturnReason): ReturnDisposition => {
    switch (reason) {
        case "damaged":
        case "defective":
        case "quality_issue":
            return "quarantine";
        case "wrong_item":
        case "not_as_described":
        case "over_shipped":
            return "restock";
        case "customer_changed_mind":
        case "late_delivery":
            return "restock";
        default:
            return "pending_inspection";
    }
};