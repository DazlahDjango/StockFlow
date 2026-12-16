// frontend/src/components/reporting/savedReports/SavedReportEmptyState.tsx

import ReportEmptyState from "../common/ReportEmptyState";
import { Bookmark } from "lucide-react";

export interface SavedReportEmptyStateProps {
    onCreate?: () => void;
    className?: string;
}

const SavedReportEmptyState = ({ onCreate, className = "" }: SavedReportEmptyStateProps) => (
    <ReportEmptyState
        title="No saved reports yet"
        description="Save a report configuration to re-run it quickly with the same filters and parameters."
        icon={<Bookmark size={28} />}
        action={onCreate ? (
            <button type="button" className="rpt-btn rpt-btn--primary rpt-btn--sm" onClick={onCreate}>
                Save your first report
            </button>
        ) : undefined}
        className={className}
    />
);

export default SavedReportEmptyState;