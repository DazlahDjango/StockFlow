import { Warehouse, MapPin, Boxes, EllipsisVertical, Star } from "lucide-react";
import { Link } from "react-router-dom";
import type { Warehouse as WarehouseType } from "@/types/warehouse";
import WarehouseStatusBadge from "../common/WarehouseStatusBadge";

interface WarehouseCardProps {
    warehouse: WarehouseType;
    onEdit: (w: WarehouseType) => void;
    onDelete: (w: WarehouseType) => void;
    onLifecycle: (w: WarehouseType) => void;
    onSetDefault: (w: WarehouseType) => void;
}

export const WarehouseCard = ({ warehouse, onEdit, onDelete, onLifecycle, onSetDefault }: WarehouseCardProps) => {
    return (
        <div className="war-card">
            <div className="war-card-header">
                <div className="war-card-icon-wrap">
                    <Warehouse size={20} className="war-text-primary" />
                </div>
                <div className="war-card-title-group">
                    <Link to={`./${warehouse.id}`} className="war-card-title">{warehouse.name}</Link>
                    <span className="war-card-subtitle">{warehouse.code}</span>
                </div>
                <div className="war-card-actions">
                    {warehouse.is_default ? (
                        <span className="war-icon-btn war-text-primary" title="Default Warehouse"><Star size={16} fill="currentColor" /></span>
                    ) : (
                        <button className="war-icon-btn" onClick={() => onSetDefault(warehouse)} title="Set as Default"><Star size={16} /></button>
                    )}
                    <button className="war-icon-btn" onClick={() => onLifecycle(warehouse)} title="Manage Status"><EllipsisVertical size={16} /></button>
                </div>
            </div>
            <div className="war-card-body">
                <div className="war-card-row">
                    <MapPin size={14} className="war-text-muted" />
                    <span className="war-text-secondary truncate">{warehouse.city || "No city specified"}, {warehouse.country || "No country"}</span>
                </div>
                <div className="war-card-row">
                    <Boxes size={14} className="war-text-muted" />
                    <span className="war-text-secondary">{warehouse.location_count || 0} Locations</span>
                    <span className="war-text-muted">•</span>
                    <span className="war-text-secondary">{warehouse.assignment_count || 0} Staff</span>
                </div>
            </div>
            <div className="war-card-footer">
                <WarehouseStatusBadge status={warehouse.status} />
                <div className="war-card-footer-actions">
                    <button className="war-btn-ghost war-text-sm" onClick={() => onEdit(warehouse)}>Edit</button>
                    <button className="war-btn-ghost war-text-sm war-text-danger" onClick={() => onDelete(warehouse)}>Delete</button>
                </div>
            </div>
        </div>
    );
};

export default WarehouseCard;