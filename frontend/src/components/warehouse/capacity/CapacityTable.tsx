import { Box, MoreVertical } from "lucide-react";
import type { Capacity } from "@/types/warehouse";
import CapacityUtilizationBar from "./CapacityUtilizationBar";
import CapacityBadge from "../common/CapacityBadge";

interface CapacityTableProps {
    data: Capacity[];
    onEditLimit: (c: Capacity) => void;
    onDelete: (c: Capacity) => void;
}

export const CapacityTable = ({ data, onEditLimit, onDelete }: CapacityTableProps) => {
    return (
        <div className="war-table-wrap">
            <table className="war-table">
                <thead>
                    <tr>
                        <th>Scope</th>
                        <th>Unit</th>
                        <th>Utilization</th>
                        <th>Status</th>
                        <th className="war-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {data.map((capacity) => (
                        <tr key={capacity.id}>
                            <td>
                                <div className="war-table-cell-main">
                                    <div className="war-table-icon"><Box size={16} /></div>
                                    <div>
                                        <div className="war-table-link">{capacity.location_id ? `Location ${capacity.location_id}` : "Warehouse-wide"}</div>
                                        <div className="war-table-subtext">{capacity.is_enabled ? "Enabled" : "Disabled"}</div>
                                    </div>
                                </div>
                            </td>
                            <td className="capitalize war-text-muted">{capacity.unit}</td>
                            <td>
                                <div className="war-flex-row" style={{ minWidth: 200 }}>
                                    <CapacityUtilizationBar used={capacity.used} capacity={capacity.capacity} />
                                </div>
                            </td>
                            <td><CapacityBadge used={capacity.used} capacity={capacity.capacity} /></td>
                            <td className="war-text-right">
                                <div className="war-table-actions">
                                    <button className="war-icon-btn" onClick={() => onEditLimit(capacity)} title="Edit Limit"><MoreVertical size={16} /></button>
                                    <button className="war-icon-btn war-text-danger" onClick={() => onDelete(capacity)} title="Delete">X</button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default CapacityTable;