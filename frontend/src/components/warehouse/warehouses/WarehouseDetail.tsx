import { useParams, Link, Outlet, useNavigate } from "react-router-dom";
import { ArrowLeft, Settings, MapPin, Boxes, Users, Edit } from "lucide-react";
import { useWarehouse } from "@/hooks/warehouse/useWarehouses";
import WarehouseStatusBadge from "../common/WarehouseStatusBadge";

export const WarehouseDetail = ({ slug }: { slug: string }) => {
    const { id } = useParams();
    const navigate = useNavigate();
    const { entity: warehouse, loading } = useWarehouse(slug, id);

    if (loading) return <div className="war-p-8">Loading warehouse details...</div>;
    if (!warehouse) return <div className="war-p-8">Warehouse not found.</div>;

    return (
        <div className="war-page-container">
            <div className="war-page-header">
                <div className="war-flex-row">
                    <button className="war-icon-btn" onClick={() => navigate("..")}><ArrowLeft size={20} /></button>
                    <div>
                        <div className="war-flex-row">
                            <h1 className="war-page-title">{warehouse.name}</h1>
                            <WarehouseStatusBadge status={warehouse.status} />
                        </div>
                        <p className="war-text-secondary">{warehouse.code}</p>
                    </div>
                </div>
                <div className="war-flex-row">
                    <button className="war-btn-secondary"><Edit size={16} /> Edit</button>
                    <Link to="settings" className="war-btn-secondary"><Settings size={16} /> Settings</Link>
                </div>
            </div>

            <div className="war-stats-grid">
                <div className="war-stat-card">
                    <div className="war-stat-icon"><MapPin size={20} /></div>
                    <div className="war-stat-info">
                        <span className="war-stat-label">Location</span>
                        <span className="war-stat-value">{warehouse.city || "Not set"}</span>
                    </div>
                </div>
                <div className="war-stat-card">
                    <div className="war-stat-icon"><Boxes size={20} /></div>
                    <div className="war-stat-info">
                        <span className="war-stat-label">Locations</span>
                        <span className="war-stat-value">{warehouse.location_count || 0}</span>
                    </div>
                </div>
                <div className="war-stat-card">
                    <div className="war-stat-icon"><Users size={20} /></div>
                    <div className="war-stat-info">
                        <span className="war-stat-label">Assigned Staff</span>
                        <span className="war-stat-value">{warehouse.assignment_count || 0}</span>
                    </div>
                </div>
            </div>

            <div className="war-tabs">
                <Link to="locations" className="war-tab">Locations</Link>
                <Link to="assignments" className="war-tab">Staff Assignments</Link>
                <Link to="capacities" className="war-tab">Capacity</Link>
            </div>

            <div className="war-tab-content">
                <Outlet context={{ warehouse }} />
            </div>
        </div>
    );
};

export default WarehouseDetail;