import { MapPin, MoreVertical } from "lucide-react";
import { Link } from "react-router-dom";
import type { Location } from "@/types/warehouse";
import LocationStatusBadge from "../common/LocationStatusBadge";
import LocationPathBreadcrumbs from "../common/LocationPathBreadcrumbs";

interface LocationTreeTableProps {
    data: Location[];
    warehouseId: number | string;
    onEdit: (loc: any) => void;
    onDelete: (loc: any) => void;
    onMove: (loc: any) => void;
    onSetDefault: (loc: any) => void;
}

export const LocationTreeTable = ({ data, warehouseId, onEdit, onDelete, onMove, onSetDefault }: LocationTreeTableProps) => {
    return (
        <div className="war-table-wrap">
            <table className="war-table">
                <thead>
                    <tr>
                        <th>Location</th>
                        <th>Path</th>
                        <th>Type</th>
                        <th>Status</th>
                        <th>Defaults</th>
                        <th className="war-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {data.map((loc) => (
                        <tr key={loc.id}>
                            <td>
                                <div className="war-table-cell-main">
                                    <div className="war-table-icon"><MapPin size={16} /></div>
                                    <div>
                                        <Link to={`./${loc.id}`} className="war-table-link">{loc.name}</Link>
                                        <div className="war-table-subtext">{loc.code}</div>
                                    </div>
                                </div>
                            </td>
                            <td><LocationPathBreadcrumbs path={loc.path} /></td>
                            <td className="war-text-muted capitalize">{loc.location_type}</td>
                            <td><LocationStatusBadge status={loc.status} /></td>
                            <td className="war-text-muted">
                                <div className="war-flex-row gap-1">
                                    {loc.is_default_receiving && <span className="war-badge war-badge-primary">Receiving</span>}
                                    {loc.is_default_dispatch && <span className="war-badge war-badge-primary">Dispatch</span>}
                                    {loc.is_default_returns && <span className="war-badge war-badge-primary">Returns</span>}
                                    {loc.is_default_quarantine && <span className="war-badge war-badge-primary">Quarantine</span>}
                                </div>
                            </td>
                            <td className="war-text-right">
                                <div className="war-table-actions">
                                    <button className="war-icon-btn" onClick={() => onSetDefault(loc)} title="Set Default"><MapPin size={16} /></button>
                                    <button className="war-icon-btn" onClick={() => onEdit(loc)} title="Edit"><MoreVertical size={16} /></button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default LocationTreeTable;