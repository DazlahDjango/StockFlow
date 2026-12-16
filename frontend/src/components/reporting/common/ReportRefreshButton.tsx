// frontend/src/components/reporting/common/ReportRefreshButton.tsx

import { LuRefreshCw } from "react-icons/lu";

export interface ReportRefreshButtonProps {
    onClick: () => void;
    loading?: boolean;
    label?: string;
    className?: string;
}

const ReportRefreshButton = ({ onClick, loading = false, label = "Refresh", className = "" }: ReportRefreshButtonProps) => (
    <button type="button" className={`rpt-btn rpt-btn--ghost rpt-btn--sm ${className}`.trim()} onClick={onClick} disabled={loading}>
        <LuRefreshCw size={14} className={loading ? "rpt-spin" : ""} />
        <span>{loading ? "Refreshing…" : label}</span>
    </button>
);

export default ReportRefreshButton;