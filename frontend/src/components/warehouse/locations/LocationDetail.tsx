import { useParams, Link, Outlet, useNavigate } from "react-router-dom";
import { ArrowLeft, MapPin, Boxes, Settings } from "lucide-react";
import { useLocation } from "@/hooks/warehouse/useLocations";
import LocationStatusBadge from "../common/LocationStatusBadge";
import LocationPathBreadcrumbs from "../common/LocationPathBreadcrumbs";

export const LocationDetail = ({ slug, warehouseId }: { slug: string, warehouseId: number | string }) => {
    const { id } = useParams();
    const navigate = useNavigate();
    const { entity: location, loading } = useLocation(slug, warehouseId, id);

    if (loading) return <div className="war-p-8">Loading location...</div>;
    if (!location) return <div className="war-p-8">Location not found.</div>;

    return (
        <div className="war-page-container">
            <div className="war-page-header">
                <div className="war-flex-row">
                    <button className="war-icon-btn" onClick={() => navigate("../..")}><ArrowLeft size={20} /></button>
                    <div>
                        <div className="war-flex-row">
                            <h1 className="war-page-title">{location.name}</h1>
                            <LocationStatusBadge status={location.status} />
                        </div>
                        <LocationPathBreadcrumbs path={location.path} />
                    </div>
                </div>
                <div className="war-flex-row">
                    <button className="war-btn-secondary"><Settings size={16} /> Settings</button>
                </div>
            </div>

            <div className="war-stats-grid">
                <div className="war-stat-card">
                    <div className="war-stat-icon"><Boxes size={20} /></div>
                    <div className="war-stat-info">
                        <span className="war-stat-label">Type</span>
                        <span className="war-stat-value capitalize">{location.location_type}</span>
                    </div>
                </div>
                <div className="war-stat-card">
                    <div className="war-stat-icon"><MapPin size={20} /></div>
                    <div className="war-stat-info">
                        <span className="war-stat-label">Barcode</span>
                        <span className="war-stat-value">{location.barcode || "Not set"}</span>
                    </div>
                </div>
            </div>

            <div className="war-tabs">
                <Link to="capacity" className="war-tab">Capacity</Link>
                <Link to="stock" className="war-tab">Current Stock</Link>
            </div>

            <div className="war-tab-content">
                <Outlet context={{ location }} />
            </div>
        </div>
    );
};

export default LocationDetail;