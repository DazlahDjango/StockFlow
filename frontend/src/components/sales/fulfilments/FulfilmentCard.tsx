// frontend/src/components/sales/fulfilments/FulfilmentCard.tsx

import { Package, Truck, Eye, PlayCircle } from "lucide-react";
import { SalesStatusTag, QuantityText, SalesScopeGuard } from "../common";
import { describeFulfilmentStatus } from "@/utils/sales";
import type { FulfilmentListItem } from "@/types/sales";

interface FulfilmentCardProps {
    fulfilment: FulfilmentListItem;
    onView: (id: string) => void;
    onStartPicking: (id: string) => void;
    onViewDetail: (id: string) => void;
}

export const FulfilmentCard = ({ fulfilment, onView, onStartPicking, onViewDetail }: FulfilmentCardProps) => {
    return (
        <div className="sls-card sls-fulfilment-card" onClick={() => onViewDetail(fulfilment.id)}>
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h3 className="sls-card-title">{fulfilment.fulfilment_number}</h3>
                    <span className="sls-card-subtitle">Order: {fulfilment.order_id.slice(0, 8)}</span>
                </div>
                <SalesStatusTag descriptor={describeFulfilmentStatus(fulfilment.status)} size="sm" />
            </div>

            <div className="sls-card-body">
                <div className="sls-card-row">
                    <Package size={14} className="sls-icon-muted" />
                    <span>Qty: <QuantityText value={fulfilment.quantity_fulfilled} /> / <QuantityText value={fulfilment.quantity_required} variant="muted" /></span>
                </div>
                <div className="sls-card-row">
                    <Truck size={14} className="sls-icon-muted" />
                    <span>Warehouse: {fulfilment.warehouse_id || "Default"}</span>
                </div>
            </div>

            <div className="sls-card-actions" onClick={(e) => e.stopPropagation()}>
                <button className="sls-icon-btn" onClick={() => onView(fulfilment.id)} title="View"><Eye size={16} /></button>
                <SalesScopeGuard permissions={["sales.fulfilment.pick"]}>
                    {fulfilment.status === "pending" && (
                        <button className="sls-icon-btn sls-text-primary" onClick={() => onStartPicking(fulfilment.id)} title="Start Picking"><PlayCircle size={16} /></button>
                    )}
                </SalesScopeGuard>
            </div>
        </div>
    );
};

export default FulfilmentCard;