// frontend/src/components/reporting/detail/MovementSummaryPanel.tsx

import ReportPanel from "../common/ReportPanel";
import MovementByTypeChart from "./MovementByTypeChart";
import MovementByDirectionChart from "./MovementByDirectionChart";
import MovementVolumeByDayChart from "./MovementVolumeByDayChart";
import MovementVolumeByWarehouseChart from "./MovementVolumeByWarehouseChart";
import MovementByReasonTable from "./MovementByReasonTable";
import type { MovementSummaryData } from "@/types/reporting";

export interface MovementSummaryPanelProps {
    data: MovementSummaryData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    className?: string;
}

const MovementSummaryPanel = ({ data, loading = false, error = null, onRetry, className = "" }: MovementSummaryPanelProps) => {
    const isEmpty = !data || (data.by_type.length === 0 && data.by_direction.length === 0 && data.by_reason.length === 0);
    return (
        <ReportPanel
            title="Movement summary"
            subtitle="Stock movement breakdown by type, direction, reason and volume"
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={isEmpty && !loading}
            emptyMessage="No movement summary available."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            {data && (
                <div className="rpt-movement-summary-panel">
                    <div className="rpt-movement-summary-panel__grid">
                        <MovementByTypeChart rows={data.by_type} />
                        <MovementByDirectionChart rows={data.by_direction} />
                    </div>
                    <div className="rpt-movement-summary-panel__grid">
                        <MovementVolumeByDayChart rows={data.volume_by_day} />
                        <MovementVolumeByWarehouseChart rows={data.volume_by_warehouse} />
                    </div>
                    <div className="rpt-movement-summary-panel__reasons">
                        <h4 className="rpt-movement-chart__title">By reason</h4>
                        <MovementByReasonTable rows={data.by_reason} />
                    </div>
                </div>
            )}
        </ReportPanel>
    );
};

export default MovementSummaryPanel;