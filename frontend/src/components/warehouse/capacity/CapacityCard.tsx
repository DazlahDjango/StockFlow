import { Box, MoreVertical } from "lucide-react";
import type { Capacity } from "@/types/warehouse";
import CapacityUtilizationBar from "./CapacityUtilizationBar";
import CapacityBadge from "../common/CapacityBadge";

interface CapacityCardProps {
    capacity: Capacity;
    onEditLimit: (c: Capacity) => void;
    onDelete: (c: Capacity) => void;
}

export const CapacityCard = ({ capacity, onEditLimit, onDelete }: CapacityCardProps) => {
    return (
        <div className="war-card">
            <div className="war-card-header">
                <div className="war-card-icon-wrap">
                    <Box size={20} className="war-text-primary" />
                </div>
                <div className="war-card-title-group">
                    <span className="war-card-title capitalize">{capacity.unit} Limit</span>
                    <span className="war-card-subtitle">{capacity.location_id ? `Location ID: ${capacity.location_id}` : "Warehouse-wide"}</span>
                </div>
                <div className="war-card-actions">
                    <button className="war-icon-btn" onClick={() => onEditLimit(capacity)}><MoreVertical size={16} /></button>
                </div>
            </div>
            <div className="war-card-body">
                <div className="war-flex-row" style={{ justifyContent: "space-between" }}>
                    <span className="war-text-muted text-sm">{parseFloat(capacity.used).toFixed(0)} / {parseFloat(capacity.capacity).toFixed(0)}</span>
                    <CapacityBadge used={capacity.used} capacity={capacity.capacity} />
                </div>
                <CapacityUtilizationBar used={capacity.used} capacity={capacity.capacity} />
            </div>
            <div className="war-card-footer">
                <span className={`war-badge ${capacity.is_enabled ? "war-badge-success" : "war-badge-muted"}`}>
                    {capacity.is_enabled ? "Enabled" : "Disabled"}
                </span>
                <button className="war-btn-ghost war-text-sm war-text-danger" onClick={() => onDelete(capacity)}>Delete</button>
            </div>
        </div>
    );
};

export default CapacityCard;