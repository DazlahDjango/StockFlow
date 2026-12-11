// frontend/src/components/sales/orders/OrderAllowedTransitionsPanel.tsx

import { ArrowRight } from "lucide-react";
import { OrderStatusBadge } from "../common";
import type { SalesOrderAllowedTransitions } from "@/types/sales";

interface OrderAllowedTransitionsPanelProps {
    transitions: SalesOrderAllowedTransitions | null;
}

export const OrderAllowedTransitionsPanel = ({ transitions }: OrderAllowedTransitionsPanelProps) => {
    if (!transitions || transitions.transitions.length === 0) {
        return <div className="sls-text-muted sls-text-sm">No further transitions available for this order state.</div>;
    }

    return (
        <div className="sls-transitions-panel">
            <h4 className="sls-panel-title">Allowed Transitions</h4>
            <div className="sls-flex sls-gap-2 sls-flex-wrap">
                {transitions.transitions.map((status, i) => (
                    <div key={status} className="sls-flex sls-items-center sls-gap-2">
                        {i > 0 && <ArrowRight size={14} className="sls-icon-muted" />}
                        <OrderStatusBadge status={status} size="sm" />
                    </div>
                ))}
            </div>
        </div>
    );
};

export default OrderAllowedTransitionsPanel;