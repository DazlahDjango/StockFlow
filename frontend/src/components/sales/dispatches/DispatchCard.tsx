// frontend/src/components/sales/dispatches/DispatchCard.tsx

import { Truck, MapPin, Calendar, Eye, PlayCircle } from "lucide-react";
import { SalesStatusTag, QuantityText, SalesScopeGuard } from "../common";
import { describeDispatchStatus } from "@/utils/sales";
import type { DispatchListItem } from "@/types/sales";

interface DispatchCardProps {
    dispatch: DispatchListItem;
    onView: (id: string) => void;
    onMarkInTransit: (id: string) => void;
}

export const DispatchCard = ({ dispatch, onView, onMarkInTransit }: DispatchCardProps) => {
    return (
        <div className="sls-card sls-dispatch-card" onClick={() => onView(dispatch.id)}>
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h3 className="sls-card-title">{dispatch.dispatch_number}</h3>
                    <span className="sls-card-subtitle">{dispatch.carrier || "No Carrier"}</span>
                </div>
                <SalesStatusTag descriptor={describeDispatchStatus(dispatch.status)} size="sm" />
            </div>

            <div className="sls-card-body">
                <div className="sls-card-row">
                    <Truck size={14} className="sls-icon-muted" />
                    <span>Tracking: {dispatch.tracking_number || "N/A"}</span>
                </div>
                <div className="sls-card-row">
                    <MapPin size={14} className="sls-icon-muted" />
                    <span>Qty: <QuantityText value={dispatch.quantity_dispatched} /></span>
                </div>
                <div className="sls-card-row">
                    <Calendar size={14} className="sls-icon-muted" />
                    <span>{dispatch.dispatched_at ? new Date(dispatch.dispatched_at).toLocaleDateString() : "Not dispatched"}</span>
                </div>
            </div>

            <div className="sls-card-actions" onClick={(e) => e.stopPropagation()}>
                <button className="sls-icon-btn" onClick={() => onView(dispatch.id)} title="View"><Eye size={16} /></button>
                <SalesScopeGuard permissions={["sales.dispatch.confirm"]}>
                    {["draft", "ready"].includes(dispatch.status) && (
                        <button className="sls-icon-btn sls-text-primary" onClick={() => onMarkInTransit(dispatch.id)} title="Mark In Transit"><PlayCircle size={16} /></button>
                    )}
                </SalesScopeGuard>
            </div>
        </div>
    );
};

export default DispatchCard;