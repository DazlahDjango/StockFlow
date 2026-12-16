// frontend/src/components/reporting/dashboard/LowStockAlertPanel.tsx

import ReportPanel from "../common/ReportPanel";
import LowStockRow from "./LowStockRow";
import type { LowStockData } from "@/types/reporting";

export interface LowStockAlertPanelProps {
    data: LowStockData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    threshold?: number;
    onThresholdChange?: (value: number) => void;
    onViewAll?: () => void;
    onRowClick?: (productId: string) => void;
    className?: string;
}

const LowStockAlertPanel = ({ data, loading = false, error = null, onRetry, onViewAll, onRowClick, className = "" }: LowStockAlertPanelProps) => {
    const rows = data?.rows ?? [];
    return (
        <ReportPanel
            title="Low stock alert"
            subtitle="Products at or below their reorder threshold"
            actions={onViewAll ? (
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={onViewAll}>
                    View all
                </button>
            ) : undefined}
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={rows.length === 0 && !loading}
            emptyMessage="No low-stock items. Set a threshold to check for reorder needs."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            <ul className="rpt-low-stock-list">
                {rows.map((row) => (
                    <li key={`${row.product_id}-${row.warehouse_id}`} className="rpt-low-stock-list__item">
                        <LowStockRow row={row} onClick={onRowClick ? () => onRowClick(row.product_id) : undefined} />
                    </li>
                ))}
            </ul>
        </ReportPanel>
    );
};

export default LowStockAlertPanel;