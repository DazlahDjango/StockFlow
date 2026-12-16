// frontend/src/components/reporting/exports/ExportProgress.tsx

import { Loader } from "lucide-react";
import { EXPORT_STATUS_LABELS } from "@/constants/api/reporting";
import type { ExportStatus } from "@/constants/api/reporting";

export interface ExportProgressProps {
    status: ExportStatus;
    polling?: boolean;
    className?: string;
}

const ExportProgress = ({ status, polling = false, className = "" }: ExportProgressProps) => {
    if (status === "completed" || status === "failed" || status === "cancelled") return null;
    return (
        <div className={`rpt-export-progress ${className}`.trim()} role="status" aria-live="polite">
            <Loader size={14} className="rpt-spin" />
            <span className="rpt-export-progress__label">{EXPORT_STATUS_LABELS[status] ?? status}{polling ? "…" : ""}</span>
        </div>
    );
};

export default ExportProgress;