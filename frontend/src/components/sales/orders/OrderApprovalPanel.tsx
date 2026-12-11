// frontend/src/components/sales/orders/OrderApprovalPanel.tsx

import { Check, X, ArrowUpCircle, RotateCcw } from "lucide-react";
import { SalesScopeGuard } from "../common";
import type { SalesOrder } from "@/types/sales";

interface OrderApprovalPanelProps {
    order: SalesOrder;
    onApprove: () => void;
    onReject: () => void;
    onEscalate: () => void;
    onWithdraw: () => void;
}

export const OrderApprovalPanel = ({ order, onApprove, onReject, onEscalate, onWithdraw }: OrderApprovalPanelProps) => {
    if (order.status !== "pending_approval") return null;

    return (
        <div className="sls-approval-panel sls-card">
            <h4 className="sls-card-title">Approval Required</h4>
            <p className="sls-text-muted sls-text-sm sls-mb-4">This order is pending approval. Review the details and take action.</p>
            <div className="sls-flex sls-gap-2 sls-flex-wrap">
                <SalesScopeGuard permissions={["sales.order.approve"]}>
                    <button className="sls-btn sls-btn-primary sls-btn-sm" onClick={onApprove}><Check size={14} /> Approve</button>
                </SalesScopeGuard>
                <SalesScopeGuard permissions={["sales.order.reject"]}>
                    <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={onReject}><X size={14} /> Reject</button>
                </SalesScopeGuard>
                <SalesScopeGuard permissions={["sales.order.approve"]}>
                    <button className="sls-btn sls-btn-secondary sls-btn-sm" onClick={onEscalate}><ArrowUpCircle size={14} /> Escalate</button>
                </SalesScopeGuard>
                <button className="sls-btn sls-btn-secondary sls-btn-sm" onClick={onWithdraw}><RotateCcw size={14} /> Withdraw</button>
            </div>
        </div>
    );
};

export default OrderApprovalPanel;