import { Warehouse, EllipsisVertical, Star, Edit } from "lucide-react";
import { Link } from "react-router-dom";
import type { Warehouse as WarehouseType } from "@/types/warehouse";
import WarehouseStatusBadge from "../common/WarehouseStatusBadge";

interface WarehouseTableProps {
    data: WarehouseType[];
    onEdit: (w: WarehouseType) => void;
    onDelete: (w: WarehouseType) => void;
    onLifecycle: (w: WarehouseType) => void;
    onSetDefault: (w: WarehouseType) => void;
}

export const WarehouseTable = ({ data, onEdit, onDelete, onLifecycle, onSetDefault }: WarehouseTableProps) => {
    return (
        <div className="war-table-wrap">
            <table className="war-table">
                <thead>
                    <tr>
                        <th>Warehouse</th>
                        <th>Code</th>
                        <th>Status</th>
                        <th>Locations</th>
                        <th>Staff</th>
                        <th className="war-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {data.map((warehouse) => (
                        <tr key={warehouse.id}>
                            <td>
                                <div className="war-table-cell-main">
                                    <div className="war-table-icon"><Warehouse size={16} /></div>
                                    <div>
                                        <Link to={`./${warehouse.id}`} className="war-table-link">{warehouse.name}</Link>
                                        <div className="war-table-subtext">{warehouse.city || "No city"}</div>
                                    </div>
                                    {warehouse.is_default && <span title="Default Warehouse"><Star size={12} className="war-text-primary" fill="currentColor" /></span>}
                                </div>
                            </td>
                            <td className="war-text-muted">{warehouse.code}</td>
                            <td><WarehouseStatusBadge status={warehouse.status} /></td>
                            <td className="war-text-muted">{warehouse.location_count || 0}</td>
                            <td className="war-text-muted">{warehouse.assignment_count || 0}</td>
                            <td className="war-text-right">
                                <div className="war-table-actions">
                                    {!warehouse.is_default && (
                                        <button className="war-icon-btn" onClick={() => onSetDefault(warehouse)} title="Set as Default">
                                            <Star size={16} />
                                        </button>
                                    )}
                                    <button className="war-icon-btn" onClick={() => onEdit(warehouse)} title="Edit Warehouse">
                                        <Edit size={16} />
                                    </button>
                                    <button className="war-icon-btn" onClick={() => onLifecycle(warehouse)} title="Manage Lifecycle">
                                        <EllipsisVertical size={16} />
                                    </button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default WarehouseTable;