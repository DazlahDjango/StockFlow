import { type FC } from "react";
import { Edit, Trash2, Power, PowerOff } from "lucide-react";
import type { StockMovementReason } from "@/types/inventory";
import MovementTypeBadge from "../common/MovementTypeBadge";

interface ReasonTableProps {
    reasons: StockMovementReason[];
    onEdit: (reason: StockMovementReason) => void;
    onDelete: (reason: StockMovementReason) => void;
    onToggle: (reason: StockMovementReason) => void;
}

export const ReasonTable: FC<ReasonTableProps> = ({ reasons, onEdit, onDelete, onToggle }) => {
    return (
        <div className="inv-table-container">
            <table className="inv-table">
                <thead>
                    <tr>
                        <th>Code</th>
                        <th>Label</th>
                        <th>Movement Type</th>
                        <th>Status</th>
                        <th>Origin</th>
                        <th className="inv-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {reasons.map((reason) => (
                        <tr key={reason.id} className="inv-table-row">
                            <td className="inv-font-mono inv-text-secondary">{reason.code}</td>
                            <td className="inv-font-medium">{reason.label}</td>
                            <td><MovementTypeBadge type={reason.movement_type} /></td>
                            <td>
                                <span className={`inv-badge ${reason.is_active ? "inv-badge-success" : "inv-badge-neutral"}`}>
                                    {reason.is_active ? "Active" : "Inactive"}
                                </span>
                            </td>
                            <td>
                                {reason.is_system ? (
                                    <span className="inv-badge inv-badge-primary">System</span>
                                ) : (
                                    <span className="inv-badge inv-badge-neutral">Custom</span>
                                )}
                            </td>
                            <td className="inv-text-right inv-flex inv-justify-end inv-gap-2">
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
                            </td>
                        </tr>
                    ))}
                    {reasons.length === 0 && (
                        <tr>
                            <td colSpan={6} className="inv-text-center inv-text-muted inv-py-8">
                                No reasons found.
                            </td>
                        </tr>
                    )}
                </tbody>
            </table>
        </div>
    );
};

export default ReasonTable;