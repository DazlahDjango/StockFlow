// frontend/src/components/sales/returns/ReturnTable.tsx

import { Eye, CheckCircle } from "lucide-react";
import { SalesStatusTag, QuantityText, MoneyText, SalesTableShell, SalesScopeGuard } from "../common";
import { describeReturnStatus } from "@/utils/sales";
import type { ReturnOrderListItem } from "@/types/sales";

interface ReturnTableProps {
    items: ReturnOrderListItem[];
    isLoading: boolean;
    onView: (id: string) => void;
    onApprove: (id: string) => void;
}

export const ReturnTable = ({ items, isLoading, onView, onApprove }: ReturnTableProps) => {
    const header = (
        <tr>
            <th>Return #</th>
            <th>Order</th>
            <th>Status</th>
            <th>Reason</th>
            <th className="sls-text-right">Qty</th>
            <th className="sls-text-right">Refund</th>
            <th className="sls-text-right">Actions</th>
        </tr>
    );

    const renderRow = (r: ReturnOrderListItem) => (
        <tr key={r.id} className="sls-table-row">
            <td>
                <div className="sls-table-primary">
                    <span className="sls-font-medium">{r.return_number}</span>
                    <span className="sls-text-muted sls-text-sm">{new Date(r.created_at).toLocaleDateString()}</span>
                </div>
            </td>
            <td className="sls-text-sm">{r.order_id.slice(0, 8)}</td>
            <td><SalesStatusTag descriptor={describeReturnStatus(r.status)} size="sm" /></td>
            <td className="sls-capitalize">{r.reason.replace(/_/g, " ")}</td>
            <td className="sls-text-right"><QuantityText value={r.quantity_returned} /></td>
            <td className="sls-text-right"><MoneyText value={r.refund_amount} /></td>
            <td>
                <div className="sls-table-actions">
                    <button className="sls-icon-btn" onClick={() => onView(r.id)} title="View"><Eye size={16} /></button>
                    <SalesScopeGuard permissions={["sales.return.approve"]}>
                        {["requested", "pending_approval"].includes(r.status) && (
                            <button className="sls-icon-btn sls-text-success" onClick={() => onApprove(r.id)} title="Approve"><CheckCircle size={16} /></button>
                        )}
                    </SalesScopeGuard>
                </div>
            </td>
        </tr>
    );

    return (
        <SalesTableShell isLoading={isLoading} isEmpty={items.length === 0} header={<table className="sls-table"><thead>{header}</thead></table>}>
            <table className="sls-table">
                <thead>{header}</thead>
                <tbody>{items.map(renderRow)}</tbody>
            </table>
        </SalesTableShell>
    );
};

export default ReturnTable;