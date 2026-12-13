import type { StockTransfer, TransferStatus } from "../../types/inventory";

export const canApproveTransfer = (transfer: StockTransfer): boolean => transfer.status === "draft";
export const canCompleteTransfer = (transfer: StockTransfer): boolean => transfer.status === "approved" || transfer.status === "in_transit";
export const canCancelTransfer = (transfer: StockTransfer): boolean => ["draft", "pending", "approved"].includes(transfer.status);
export const isTransferClosed = (status: TransferStatus): boolean => status === "completed" || status === "cancelled";