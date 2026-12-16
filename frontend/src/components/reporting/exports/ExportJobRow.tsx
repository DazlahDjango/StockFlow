// frontend/src/components/reporting/exports/ExportJobRow.tsx

import { Eye, Ban, Trash2, Clock, CalendarDays } from "lucide-react";
import ExportJobStatusBadge from "./ExportJobStatusBadge";
import ExportDownloadButton from "./ExportDownloadButton";
import { canCancel, canDelete, formatLabel, isExpired } from "@/utils/reporting";
import { formatDateTime, formatNumber, fileSizeLabel } from "@/utils/reporting";
import type { ExportJob } from "@/types/reporting";

export interface ExportJobRowProps {
    job: ExportJob;
    onView?: (job: ExportJob) => void;
    onDownload?: (job: ExportJob, fileName: string) => void;
    onCancel?: (job: ExportJob) => void;
    onDelete?: (job: ExportJob) => void;
    downloadLoading?: boolean;
    className?: string;
}

const ExportJobRow = ({ job, onView, onDownload, onCancel, onDelete, downloadLoading = false, className = "" }: ExportJobRowProps) => {
    const expired = isExpired(job);
    return (
        <div className={`rpt-export-row ${className}`.trim()}>
            <div className="rpt-export-row__main">
                <div className="rpt-export-row__title-row">
                    <span className="rpt-export-row__title">{job.report_name || job.report_key}</span>
                    <ExportJobStatusBadge status={job.status} />
                </div>
                <span className="rpt-export-row__key">{job.report_key}</span>
                <div className="rpt-export-row__meta">
                    <span>{formatLabel(job.format)}</span>
                    {job.row_count > 0 && <span>{formatNumber(job.row_count)} rows</span>}
                    {job.file_size !== null && <span>{fileSizeLabel(job.file_size)}</span>}
                    <span><Clock size={12} /> {formatDateTime(job.created_at)}</span>
                    {job.expires_at && <span><CalendarDays size={12} /> Expires {formatDateTime(job.expires_at)}</span>}
                </div>
                {job.error_message && <p className="rpt-export-row__error">{job.error_message}</p>}
            </div>
            <div className="rpt-export-row__actions">
                {onView && (
                    <button type="button" className="rpt-icon-btn" onClick={() => onView(job)} aria-label="View details">
                        <Eye size={16} />
                    </button>
                )}
                {onDownload && job.status === "completed" && !expired && (
                    <ExportDownloadButton job={job} onDownload={onDownload} loading={downloadLoading} />
                )}
                {onCancel && canCancel(job) && (
                    <button type="button" className="rpt-icon-btn" onClick={() => onCancel(job)} aria-label="Cancel export">
                        <Ban size={16} />
                    </button>
                )}
                {onDelete && canDelete(job) && (
                    <button type="button" className="rpt-icon-btn rpt-icon-btn--danger" onClick={() => onDelete(job)} aria-label="Delete export">
                        <Trash2 size={16} />
                    </button>
                )}
            </div>
        </div>
    );
};

export default ExportJobRow;