import { type FC } from "react";
import { Edit, Trash2, Power, PowerOff } from "lucide-react";
import type { StockMovementReason } from "@/types/inventory";
import MovementTypeBadge from "../common/MovementTypeBadge";

interface ReasonCardProps {
    reason: StockMovementReason;
    onEdit: (reason: StockMovementReason) => void;
    onDelete: (reason: StockMovementReason) => void;
    onToggle: (reason: StockMovementReason) => void;
}

export const ReasonCard: FC<ReasonCardProps> = ({ reason, onEdit, onDelete, onToggle }) => {
    return (
        <div className="inv-card inv-reason-card">
            <div className="inv-card-header inv-flex inv-justify-between inv-items-start">
                <div>
                    <h3 className="inv-card-title">{reason.label}</h3>
                    <span className="inv-text-muted inv-text-sm inv-font-mono">{reason.code}</span>
                </div>
                <MovementTypeBadge type={reason.movement_type} />
            </div>
            <div className="inv-card-body inv-mt-4 inv-flex inv-justify-between inv-items-center">
                <div className="inv-flex inv-gap-2">
                    <span className={`inv-badge ${reason.is_active ? "inv-badge-success" : "inv-badge-neutral"}`}>
                        {reason.is_active ? "Active" : "Inactive"}
                    </span>
                    {reason.is_system && (
                        <span className="inv-badge inv-badge-primary">System</span>
                    )}
                </div>
                <div className="inv-flex inv-gap-2">
                    <button type="button" className="inv-btn-icon" onClick={() => onToggle(reason)} title={reason.is_active ? "Deactivate" : "Activate"}>
                        {reason.is_active ? <PowerOff size={16} /> : <Power size={16} />}
                    </button>
                    <button type="button" className="inv-btn-icon" onClick={() => onEdit(reason)} title="Edit">
                        <Edit size={16} />
                    </button>
                    {!reason.is_system && (
                        <button type="button" className="inv-btn-icon inv-text-danger" onClick={() => onDelete(reason)} title="Delete">
                            <Trash2 size={16} />
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
};

export default ReasonCard;