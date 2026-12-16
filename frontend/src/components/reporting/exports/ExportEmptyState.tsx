// frontend/src/components/reporting/exports/ExportEmptyState.tsx

import ReportEmptyState from "../common/ReportEmptyState";
import { FileText } from "lucide-react";

export interface ExportEmptyStateProps {
    onCreate?: () => void;
    className?: string;
}

const ExportEmptyState = ({ onCreate, className = "" }: ExportEmptyStateProps) => (
    <ReportEmptyState
        title="No exports yet"
        description="Create an export from any report to get CSV, XLSX or PDF files."
        icon={<FileText size={28} />}
        action={onCreate ? (
            <button type="button" className="rpt-btn rpt-btn--primary rpt-btn--sm" onClick={onCreate}>
                Create export
            </button>
        ) : undefined}
        className={className}
    />
);

export default ExportEmptyState;