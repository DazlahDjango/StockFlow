// frontend/src/components/reporting/exports/ExportDownloadButton.tsx

import { Download, Loader } from "lucide-react";
import { canDownload, suggestedFileName } from "@/utils/reporting";
import type { ExportJob } from "@/types/reporting";

export interface ExportDownloadButtonProps {
    job: ExportJob;
    onDownload: (job: ExportJob, fileName: string) => void;
    loading?: boolean;
    className?: string;
}

const ExportDownloadButton = ({ job, onDownload, loading = false, className = "" }: ExportDownloadButtonProps) => {
    const disabled = !canDownload(job) || loading;
    const fileName = job.file_name || suggestedFileName(job.report_key, job.format);
    return (
        <button
            type="button"
            className={`rpt-btn rpt-btn--secondary rpt-btn--sm ${className}`.trim()}
            onClick={() => onDownload(job, fileName)}
            disabled={disabled}
        >
            {loading ? <Loader size={14} className="rpt-spin" /> : <Download size={14} />}
            <span>{loading ? "Downloading…" : "Download"}</span>
        </button>
    );
};

export default ExportDownloadButton;