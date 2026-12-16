// frontend/src/components/reporting/dashboard/PurchaseOrderSummaryPanel.tsx

import { useMemo } from "react";
import ReportPanel from "../common/ReportPanel";
import DonutChartPanel from "../charts/DonutChartPanel";
import { toPurchaseOrderDonut } from "@/utils/reporting";
import type { PurchaseOrderSummaryData } from "@/types/reporting";

export interface PurchaseOrderSummaryPanelProps {
    data: PurchaseOrderSummaryData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    onStatusClick?: (status: string) => void;
    onViewAll?: () => void;
    className?: string;
}

const PurchaseOrderSummaryPanel = ({ data, loading = false, error = null, onRetry, onStatusClick, onViewAll, className = "" }: PurchaseOrderSummaryPanelProps) => {
    const slices = useMemo(() => (data ? toPurchaseOrderDonut(data.segments) : []), [data]);
    return (
        <ReportPanel
            title="Purchase order summary"
            subtitle="Purchase orders by status"
            actions={onViewAll ? (
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={onViewAll}>
                    View all
                </button>
            ) : undefined}
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={slices.length === 0 && !loading}
            emptyMessage="No purchase orders to show."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            <DonutChartPanel
                slices={slices}
                centerLabel="Total POs"
                centerValue={data ? String(data.total) : undefined}
                height={200}
                onSliceClick={onStatusClick ? (slice) => onStatusClick(slice.key) : undefined}
            />
        </ReportPanel>
    );
};

export default PurchaseOrderSummaryPanel;