// frontend/src/components/sales/orders/OrderTable.tsx

import { Eye, Edit, Ban, CheckCircle } from "lucide-react";
import { OrderStatusBadge, OrderPriorityBadge, MoneyText, SalesTableShell, SalesScopeGuard } from "../common";
import type { SalesOrderListItem } from "@/types/sales";

interface OrderTableProps {
    items: SalesOrderListItem[];
    isLoading: boolean;
    onView: (id: string) => void;
    onEdit: (id: string) => void;
    onConfirm: (id: string) => void;
    onCancel: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const OrderTable = ({ items, isLoading, onView, onEdit, onConfirm, onCancel, emptyAction }: OrderTableProps) => {
    const header = (
        <tr>
            <th>Order</th>
            <th>Customer</th>
            <th>Status</th>
            <th>Priority</th>
            <th className="sls-text-right">Qty</th>
            <th className="sls-text-right">Total</th>
            <th className="sls-text-right">Actions</th>
        </tr>
    );

    const renderRow = (order: SalesOrderListItem) => (
        <tr key={order.id} className="sls-table-row">
            <td>
                <div className="sls-table-primary">
                    <span className="sls-font-medium">{order.order_number}</span>
                    <span className="sls-text-muted sls-text-sm">{new Date(order.created_at).toLocaleDateString()}</span>
                </div>
            </td>
            <td>{order.customer_name || "—"}</td>
            <td><OrderStatusBadge status={order.status} size="sm" /></td>
            <td><OrderPriorityBadge priority={order.priority} size="sm" /></td>
            <td className="sls-text-right">{order.total_ordered_quantity}</td>
            <td className="sls-text-right"><MoneyText value={order.total_amount} currency={order.currency} /></td>
            <td>
                <div className="sls-table-actions">
                    <button className="sls-icon-btn" onClick={() => onView(order.id)} title="View"><Eye size={16} /></button>
                    <SalesScopeGuard permissions={["sales.order.edit"]}>
                        <button className="sls-icon-btn" onClick={() => onEdit(order.id)} title="Edit"><Edit size={16} /></button>
                    </SalesScopeGuard>
                    <SalesScopeGuard permissions={["sales.order.confirm"]}>
                        {order.status === "draft" && (
                            <button className="sls-icon-btn sls-text-success" onClick={() => onConfirm(order.id)} title="Confirm"><CheckCircle size={16} /></button>
                        )}
                    </SalesScopeGuard>
                    <SalesScopeGuard permissions={["sales.order.cancel"]}>
                        {["draft", "confirmed", "reserved"].includes(order.status) && (
                            <button className="sls-icon-btn sls-text-danger" onClick={() => onCancel(order.id)} title="Cancel"><Ban size={16} /></button>
                        )}
                    </SalesScopeGuard>
                </div>
            </td>
        </tr>
    );

    return (
        <SalesTableShell
            isLoading={isLoading}
            isEmpty={items.length === 0}
            emptyTitle="No orders found"
            emptyDescription="Create a new order to get started."
            emptyAction={emptyAction}
            header={<table className="sls-table"><thead>{header}</thead></table>}
        >
            <table className="sls-table">
                <thead>{header}</thead>
                <tbody>{items.map(renderRow)}</tbody>
            </table>
        </SalesTableShell>
    );
};

export default OrderTable;