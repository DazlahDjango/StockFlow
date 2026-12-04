import { useWarehouseContext } from "@/contexts/warehouse";
import { useCapacityUtilization } from "@/hooks/warehouse/useCapacity";
import { Box, Users, MapPin } from "lucide-react";

export const DashboardPage = () => {
    const { warehouse, slug, warehouseId } = useWarehouseContext();
    const { data: utilization } = useCapacityUtilization(slug, warehouseId as string);

    return (
        <div className="war-page-container">
            <div className="war-page-header">
                <div>
                    <h1 className="war-page-title">{warehouse?.name || "Warehouse"} Overview</h1>
                    <p className="war-text-secondary">High-level metrics for this location.</p>
                </div>
            </div>

            <div className="war-stats-grid">
                <div className="war-stat-card">
                    <div className="war-stat-icon"><MapPin size={20} /></div>
                    <div className="war-stat-info">
                        <span className="war-stat-label">Locations</span>
                        <span className="war-stat-value">{warehouse?.location_count || 0}</span>
                    </div>
                </div>
                <div className="war-stat-card">
                    <div className="war-stat-icon"><Users size={20} /></div>
                    <div className="war-stat-info">
                        <span className="war-stat-label">Staff Assigned</span>
                        <span className="war-stat-value">{warehouse?.assignment_count || 0}</span>
                    </div>
                </div>
                <div className="war-stat-card">
                    <div className="war-stat-icon"><Box size={20} /></div>
                    <div className="war-stat-info">
                        <span className="war-stat-label">Capacity Limits</span>
                        <span className="war-stat-value">{utilization?.length || 0}</span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default DashboardPage;