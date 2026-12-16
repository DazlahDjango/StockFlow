// frontend/src/components/reporting/savedReports/SavedReportRunButton.tsx

import { Play, Loader } from "lucide-react";

export interface SavedReportRunButtonProps {
    onClick: () => void;
    loading?: boolean;
    label?: string;
    variant?: "primary" | "secondary";
    className?: string;
}

const SavedReportRunButton = ({ onClick, loading = false, label = "Run report", variant = "primary", className = "" }: SavedReportRunButtonProps) => (
    <button
        type="button"
        className={`rpt-btn rpt-btn--${variant} rpt-btn--sm ${className}`.trim()}
        onClick={onClick}
        disabled={loading}
    >
        {loading ? <Loader size={14} className="rpt-spin" /> : <Play size={14} />}
        <span>{loading ? "Running…" : label}</span>
    </button>
);

export default SavedReportRunButton;