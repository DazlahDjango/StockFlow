// frontend/src/components/sales/returns/ReturnCard.tsx

import { RotateCcw, Package, User, Eye, CheckCircle } from "lucide-react";
import { SalesStatusTag, QuantityText, MoneyText, SalesScopeGuard } from "../common";
import { describeReturnStatus } from "@/utils/sales";
import type { ReturnOrderListItem } from "@/types/sales";

interface ReturnCardProps {
    returnOrder: ReturnOrderListItem;
    onView: (id: string) => void;
    onApprove: (id: string) => void;
}

export const ReturnCard = ({ returnOrder, onView, onApprove }: ReturnCardProps) => {
    return (
        <div className="sls-card sls-return-card" onClick={() => onView(returnOrder.id)}>
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h3 className="sls-card-title">{returnOrder.return_number}</h3>
                    <span className="sls-card-subtitle">Order: {returnOrder.order_id.slice(0, 8)}</span>
                </div>
                <SalesStatusTag descriptor={describeReturnStatus(returnOrder.status)} size="sm" />
            </div>

            <div className="sls-card-body">
                <div className="sls-card-row">
                    <RotateCcw size={14} className="sls-icon-muted" />
                    <span className="sls-capitalize">{returnOrder.reason.replace(/_/g, " ")}</span>
                </div>
                <div className="sls-card-row">
                    <Package size={14} className="sls-icon-muted" />
                    <span>Qty: <QuantityText value={returnOrder.quantity_returned} /></span>
                </div>
                <div className="sls-card-row">
                    <User size={14} className="sls-icon-muted" />
                    <span>Refund: <MoneyText value={returnOrder.refund_amount} /></span>
                </div>
            </div>

            <div className="sls-card-actions" onClick={(e) => e.stopPropagation()}>
                <button className="sls-icon-btn" onClick={() => onView(returnOrder.id)} title="View"><Eye size={16} /></button>
                <SalesScopeGuard permissions={["sales.return.approve"]}>
                    {["requested", "pending_approval"].includes(returnOrder.status) && (
                        <button className="sls-icon-btn sls-text-success" onClick={() => onApprove(returnOrder.id)} title="Approve"><CheckCircle size={16} /></button>
                    )}
                </SalesScopeGuard>
            </div>
        </div>
    );
};

export default ReturnCard;