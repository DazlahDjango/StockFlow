// frontend/src/components/reporting/exports/ExportJobDetailDrawer.tsx

import { X } from "lucide-react";
import ExportJobStatusBadge from "./ExportJobStatusBadge";
import ExportDownloadButton from "./ExportDownloadButton";
import ExportProgress from "./ExportProgress";
import { exportJobDetails } from "@/utils/reporting";
import type { ExportJob } from "@/types/reporting";

export interface ExportJobDetailDrawerProps {
    open: boolean;
    job: ExportJob | null;
    onClose: () => void;
    onDownload?: (job: ExportJob, fileName: string) => void;
    downloadLoading?: boolean;
    className?: string;
}

const ExportJobDetailDrawer = ({ open, job, onClose, onDownload, downloadLoading = false, className = "" }: ExportJobDetailDrawerProps) => {
    if (!open || !job) return null;
    const details = exportJobDetails(job);
    return (
        <aside className={`rpt-drawer ${className}`.trim()} role="dialog" aria-modal="true" aria-labelledby="rpt-export-drawer-title">
            <header className="rpt-drawer__header">
                <h3 id="rpt-export-drawer-title" className="rpt-drawer__title">Export details</h3>
                <button type="button" className="rpt-icon-btn" onClick={onClose} aria-label="Close drawer">
                    <X size={16} />
                </button>
            </header>
            <div className="rpt-drawer__body">
                <div className="rpt-drawer__status">
                    <ExportJobStatusBadge status={job.status} />
                    <ExportProgress status={job.status} />
                </div>
                <dl className="rpt-detail-list">
                    {details.map((item) => (
                        <div key={item.label} className="rpt-detail-list__row">
                            <dt className="rpt-detail-list__label">{item.label}</dt>
                            <dd className="rpt-detail-list__value">{item.value}</dd>
                        </div>
                    ))}
                </dl>
                {job.error_message && <p className="rpt-drawer__error">{job.error_message}</p>}
            </div>
            <footer className="rpt-drawer__footer">
                {onDownload && job.status === "completed" && (
                    <ExportDownloadButton job={job} onDownload={onDownload} loading={downloadLoading} />
                )}
                <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={onClose}>
                    Close
                </button>
            </footer>
        </aside>
    );
};

export default ExportJobDetailDrawer;