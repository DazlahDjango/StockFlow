// frontend/src/components/reporting/dashboard/TopMovingProductsPanel.tsx

import ReportPanel from "../common/ReportPanel";
import TopMovingRow from "./TopMovingRow";
import type { TopMovingData } from "@/types/reporting";

export interface TopMovingProductsPanelProps {
    data: TopMovingData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    onViewReport?: () => void;
    onRowClick?: (productId: string | null) => void;
    className?: string;
}

const TopMovingProductsPanel = ({ data, loading = false, error = null, onRetry, onViewReport, onRowClick, className = "" }: TopMovingProductsPanelProps) => {
    const rows = data?.rows ?? [];
    return (
        <ReportPanel
            title="Top moving products"
            subtitle="Most active products by units moved"
            actions={onViewReport ? (
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={onViewReport}>
                    View report
                </button>
            ) : undefined}
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={rows.length === 0 && !loading}
            emptyMessage="No product movement in this period."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            <ul className="rpt-top-moving-list">
                {rows.map((row) => (
                    <li key={`${row.rank}-${row.product_id ?? row.sku}`} className="rpt-top-moving-list__item">
                        <TopMovingRow row={row} onClick={onRowClick ? () => onRowClick(row.product_id) : undefined} />
                    </li>
                ))}
            </ul>
        </ReportPanel>
    );
};

export default TopMovingProductsPanel;