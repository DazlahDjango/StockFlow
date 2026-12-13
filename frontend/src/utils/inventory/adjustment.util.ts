import type { StockAdjustment } from "../../types/inventory";

export const canApproveAdjustment = (adjustment: StockAdjustment): boolean => ["draft", "pending_approval"].includes(adjustment.status);
export const canRejectAdjustment = (adjustment: StockAdjustment): boolean => ["draft", "pending_approval"].includes(adjustment.status);
export const canPostAdjustment = (adjustment: StockAdjustment): boolean => adjustment.status === "approved";