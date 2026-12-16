// frontend/src/components/reporting/dashboard/InventoryOverviewPanel.tsx

import ReportPanel from "../common/ReportPanel";
import SourceBadge from "../common/SourceBadge";
import LineChartPanel from "../charts/LineChartPanel";
import { useMemo } from "react";
import { toInventoryOverviewDeltaSeries } from "@/utils/reporting";
import type { InventoryOverviewData } from "@/types/reporting";

export interface InventoryOverviewPanelProps {
    data: InventoryOverviewData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    className?: string;
}

const InventoryOverviewPanel = ({ data, loading = false, error = null, onRetry, className = "" }: InventoryOverviewPanelProps) => {
    const series = useMemo(() => (data ? toInventoryOverviewDeltaSeries(data.series) : []), [data]);
    const source = data?.source ?? "live";
    return (
        <ReportPanel
            title="Inventory overview"
            subtitle="Stock in vs stock out over the selected period"
            actions={<SourceBadge source={source} />}
            loading={loading}
            error={error}
            onRetry={onRetry}
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            <LineChartPanel
                data={series}
                series={[
                    { key: "stock_in", label: "Stock in", color: "var(--sf-success)" },
                    { key: "stock_out", label: "Stock out", color: "var(--sf-warning)" },
                ]}
                xKey="date"
                height={260}
                emptyMessage="No inventory movement data in this period."
            />
        </ReportPanel>
    );
};

export default InventoryOverviewPanel;