// frontend/src/components/reporting/dashboard/WarehouseUtilizationPanel.tsx

import ReportPanel from "../common/ReportPanel";
import WarehouseUtilizationRow from "./WarehouseUtilizationRow";
import { groupWarehouseUtilization } from "@/utils/reporting";
import type { WarehouseUtilizationData } from "@/types/reporting";

export interface WarehouseUtilizationPanelProps {
    data: WarehouseUtilizationData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    onViewAll?: () => void;
    onRowClick?: (warehouseId: string) => void;
    className?: string;
}

const WarehouseUtilizationPanel = ({ data, loading = false, error = null, onRetry, onViewAll, onRowClick, className = "" }: WarehouseUtilizationPanelProps) => {
    const grouped = data ? groupWarehouseUtilization(data.rows) : { warehouse: [], location: [] };
    const allRows = [...grouped.warehouse, ...grouped.location];
    return (
        <ReportPanel
            title="Warehouse utilization"
            subtitle="Capacity usage by warehouse and location"
            actions={onViewAll ? (
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={onViewAll}>
                    View all
                </button>
            ) : undefined}
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={allRows.length === 0 && !loading}
            emptyMessage="No capacity data configured."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            <ul className="rpt-util-list">
                {allRows.map((row, index) => (
                    <li key={`${row.scope}-${row.warehouse_id}-${row.location_id ?? index}`} className="rpt-util-list__item">
                        <WarehouseUtilizationRow row={row} onClick={onRowClick ? () => onRowClick(row.warehouse_id) : undefined} />
                    </li>
                ))}
            </ul>
        </ReportPanel>
    );
};

export default WarehouseUtilizationPanel;