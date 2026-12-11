// frontend/src/components/sales/orders/OrderCard.tsx

import { ShoppingCart, Truck, Calendar, User, Eye, Edit } from "lucide-react";
import { OrderStatusBadge, OrderPriorityBadge, MoneyText, SalesScopeGuard } from "../common";
import type { SalesOrderListItem } from "@/types/sales";

interface OrderCardProps {
    order: SalesOrderListItem;
    onView: (id: string) => void;
    onEdit: (id: string) => void;
}

export const OrderCard = ({ order, onView, onEdit }: OrderCardProps) => {
    return (
        <div className="sls-card sls-order-card" onClick={() => onView(order.id)}>
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h3 className="sls-card-title">{order.order_number}</h3>
                    <span className="sls-card-subtitle">{order.customer_name || "No Customer"}</span>
                </div>
                <div className="sls-flex sls-gap-2">
                    <OrderPriorityBadge priority={order.priority} size="sm" />
                    <OrderStatusBadge status={order.status} size="sm" />
                </div>
            </div>

            <div className="sls-card-body">
                <div className="sls-card-row">
                    <ShoppingCart size={14} className="sls-icon-muted" />
                    <span>{order.total_ordered_quantity} units ({order.total_fulfilled_quantity} fulfilled)</span>
                </div>
                <div className="sls-card-row">
                    <User size={14} className="sls-icon-muted" />
                    <span>{order.source}</span>
                </div>
                <div className="sls-card-row">
                    <Calendar size={14} className="sls-icon-muted" />
                    <span>{new Date(order.created_at).toLocaleDateString()}</span>
                </div>
                {order.expected_dispatch_at && (
                    <div className="sls-card-row">
                        <Truck size={14} className="sls-icon-muted" />
                        <span>Due: {new Date(order.expected_dispatch_at).toLocaleDateString()}</span>
                    </div>
                )}
            </div>

            <div className="sls-card-footer">
                <div className="sls-card-meta">
                    <span className="sls-text-muted">Total:</span>
                    <MoneyText value={order.total_amount} currency={order.currency} />
                </div>
            </div>

            <div className="sls-card-actions" onClick={(e) => e.stopPropagation()}>
                <button className="sls-icon-btn" onClick={() => onView(order.id)} title="View"><Eye size={16} /></button>
                <SalesScopeGuard permissions={["sales.order.edit"]}>
                    <button className="sls-icon-btn" onClick={() => onEdit(order.id)} title="Edit"><Edit size={16} /></button>
                </SalesScopeGuard>
            </div>
        </div>
    );
};

export default OrderCard;