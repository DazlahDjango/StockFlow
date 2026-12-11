// frontend/src/components/sales/orders/OrderDetail.tsx

import { SalesPageHeader, SalesStatusTag } from "../common";
import { OrderTotalsPanel } from "./OrderTotalsPanel";
import { OrderTimelinePanel } from "./OrderTimelinePanel";
import { OrderPendingAvailabilityPanel } from "./OrderPendingAvailabilityPanel";
import { OrderAllowedTransitionsPanel } from "./OrderAllowedTransitionsPanel";
import { OrderApprovalPanel } from "./OrderApprovalPanel";
import { OrderCancellationPanel } from "./OrderCancellationPanel";
import { OrderLineTable } from "./OrderLineTable";
import type { SalesOrder, SalesOrderLineListItem, CancellationListItem, SalesOrderPendingAvailabilityRow, SalesOrderAllowedTransitions } from "@/types/sales";

interface OrderDetailProps {
    tenantSlug: string;
    order: SalesOrder;
    lines: SalesOrderLineListItem[];
    cancellations: CancellationListItem[];
    availability: SalesOrderPendingAvailabilityRow[] | null;
    transitions: SalesOrderAllowedTransitions | null;
    onEdit: () => void;
    onBack: () => void;
    onConfirm: () => void;
    onHold: () => void;
    onRelease: () => void;
    onCancel: () => void;
}

export const OrderDetail = ({
    tenantSlug: _tenantSlug,
    order,
    lines,
    cancellations,
    availability,
    transitions,
    onEdit: _onEdit,
    onBack,
    onConfirm,
    onHold: _onHold,
    onRelease,
    onCancel,
}: OrderDetailProps) => {
    return (
        <div className="sls-order-detail">
            <SalesPageHeader
                title={order.order_number}
                description={`Customer: ${order.customer_name || "N/A"} | Status: ${order.status}`}
                breadcrumbs={<button onClick={onBack} className="sls-btn-text">← Back to Orders</button>}
                actions={
                    <div className="sls-flex sls-gap-2">
                        {["draft", "approved"].includes(order.status) && (
                            <button onClick={onConfirm} className="sls-btn sls-btn-primary">Confirm Order</button>
                        )}
                        {order.status === "on_hold" && (
                            <button onClick={onRelease} className="sls-btn sls-btn-warning">Release Hold</button>
                        )}
                        {["draft", "pending_approval", "approved", "confirmed"].includes(order.status) && (
                            <button onClick={onCancel} className="sls-btn sls-btn-danger">Cancel Order</button>
                        )}
                    </div>
                }
            />

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <div className="sls-card">
                    <h3 className="sls-card-title">Order Information</h3>
                    <div className="sls-detail-list">
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Customer</span>
                            <span>{order.customer_name || "N/A"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Warehouse</span>
                            <span>{order.warehouse_id || "Default"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Priority</span>
                            <SalesStatusTag descriptor={{ label: order.priority, tone: "info" }} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Created</span>
                            <span>{new Date(order.created_at).toLocaleString()}</span>
                        </div>
                    </div>
                </div>
                <OrderTotalsPanel order={order} />
            </div>

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <div className="sls-card">
                    <h3 className="sls-card-title">Order Lines</h3>
                    <OrderLineTable lines={lines} />
                </div>
                <div className="sls-flex-col sls-gap-4">
                    <OrderTimelinePanel order={order} />
                    <OrderPendingAvailabilityPanel rows={availability} />
                    <OrderAllowedTransitionsPanel transitions={transitions} />
                </div>
            </div>

            <OrderApprovalPanel
                order={order}
                onApprove={() => console.log("Approve")}
                onReject={() => console.log("Reject")}
                onEscalate={() => console.log("Escalate")}
                onWithdraw={() => console.log("Withdraw")}
            />
            <OrderCancellationPanel
                cancellations={cancellations}
                onRequestCancellation={() => console.log("Request cancellation")}
                onApproveCancellation={(id) => console.log("Approve cancel", id)}
                onRejectCancellation={(id) => console.log("Reject cancel", id)}
            />
        </div>
    );
};

export default OrderDetail;