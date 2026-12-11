// frontend/src/components/sales/orders/OrderTotalsPanel.tsx

import { MoneyText } from "../common";
import type { SalesOrder } from "@/types/sales";

interface OrderTotalsPanelProps {
    order: SalesOrder;
}

export const OrderTotalsPanel = ({ order }: OrderTotalsPanelProps) => {
    return (
        <div className="sls-order-totals-panel">
            <h4 className="sls-panel-title">Order Summary</h4>
            <div className="sls-totals-row">
                <span>Subtotal</span>
                <MoneyText value={order.subtotal} currency={order.currency} />
            </div>
            <div className="sls-totals-row">
                <span>Discount</span>
                <MoneyText value={order.discount_amount} currency={order.currency} variant="negative" />
            </div>
            <div className="sls-totals-row">
                <span>Tax</span>
                <MoneyText value={order.tax_amount} currency={order.currency} />
            </div>
            <div className="sls-totals-row">
                <span>Shipping</span>
                <MoneyText value={order.shipping_amount} currency={order.currency} />
            </div>
            <div className="sls-totals-row sls-totals-grand">
                <span>Total</span>
                <MoneyText value={order.total_amount} currency={order.currency} />
            </div>
            <div className="sls-totals-row sls-text-success">
                <span>Amount Paid</span>
                <MoneyText value={order.paid_amount} currency={order.currency} variant="positive" />
            </div>
            <div className="sls-totals-row sls-totals-due">
                <span>Balance Due</span>
                <MoneyText value={order.balance_due} currency={order.currency} variant="negative" />
            </div>
        </div>
    );
};

export default OrderTotalsPanel;