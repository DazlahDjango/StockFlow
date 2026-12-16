// frontend/src/components/reporting/dashboard/RecentActivityPanel.tsx

import ReportPanel from "../common/ReportPanel";
import RecentActivityRow from "./RecentActivityRow";
import type { RecentActivityData } from "@/types/reporting";

export interface RecentActivityPanelProps {
    data: RecentActivityData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    onViewAll?: () => void;
    onRowClick?: (id: string) => void;
    className?: string;
}

const RecentActivityPanel = ({ data, loading = false, error = null, onRetry, onViewAll, onRowClick, className = "" }: RecentActivityPanelProps) => {
    const rows = data?.rows ?? [];
    return (
        <ReportPanel
            title="Recent activity"
            subtitle="Latest events across your workspace"
            actions={onViewAll ? (
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={onViewAll}>
                    View all
                </button>
            ) : undefined}
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={rows.length === 0 && !loading}
            emptyMessage="No recent activity."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            <ul className="rpt-activity-list">
                {rows.map((row) => (
                    <li key={row.id} className="rpt-activity-list__item">
                        <RecentActivityRow row={row} onClick={onRowClick ? () => onRowClick(row.id) : undefined} />
                    </li>
                ))}
            </ul>
        </ReportPanel>
    );
};

export default RecentActivityPanel;