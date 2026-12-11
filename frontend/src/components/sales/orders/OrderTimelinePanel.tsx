// frontend/src/components/sales/orders/OrderTimelinePanel.tsx

import { TimelineList } from "../common";
import { buildOrderTimeline } from "@/utils/sales";
import type { SalesOrder } from "@/types/sales";

interface OrderTimelinePanelProps {
    order: SalesOrder;
}

export const OrderTimelinePanel = ({ order }: OrderTimelinePanelProps) => {
    const entries = buildOrderTimeline(order);
    return (
        <div className="sls-order-timeline-panel">
            <h4 className="sls-panel-title">Order Timeline</h4>
            <TimelineList entries={entries} />
        </div>
    );
};

export default OrderTimelinePanel;