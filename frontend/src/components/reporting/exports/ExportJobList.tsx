// frontend/src/components/reporting/exports/ExportJobList.tsx

import { useState } from "react";
import { RefreshCw } from "lucide-react";
import ExportJobRow from "./ExportJobRow";
import ExportJobDetailDrawer from "./ExportJobDetailDrawer";
import ExportCancelDialog from "./ExportCancelDialog";
import ExportDeleteDialog from "./ExportDeleteDialog";
import ExportEmptyState from "./ExportEmptyState";
import ExportListSkeleton from "./ExportListSkeleton";
import ReportErrorState from "../common/ReportErrorState";
import { useExports } from "@/hooks/reporting/useExports";
import { useReportPolling } from "@/hooks/reporting/useReportPolling";
import type { ExportJob } from "@/types/reporting";

export interface ExportJobListProps {
    slug: string;
    autoLoad?: boolean;
    onCreate?: () => void;
    className?: string;
}

const ExportJobList = ({ slug, autoLoad = true, onCreate, className = "" }: ExportJobListProps) => {
    const { jobs, jobsLoading, jobsError, jobsEmpty, loadJobs, cancel, remove, download, downloadLoading, pollStatus } = useExports({ slug });
    const [selectedJob, setSelectedJob] = useState<ExportJob | null>(null);
    const [cancelTarget, setCancelTarget] = useState<ExportJob | null>(null);
    const [deleteTarget, setDeleteTarget] = useState<ExportJob | null>(null);
    const [canceling, setCanceling] = useState(false);
    const [deleting, setDeleting] = useState(false);

    const activeJob = selectedJob ?? jobs.find((job) => job.status === "running" || job.status === "pending") ?? null;
    useReportPolling({ jobId: activeJob?.id ?? null, status: activeJob?.status ?? null, poll: (id) => pollStatus(id), enabled: Boolean(activeJob) });

    const handleCancel = async () => {
        if (!cancelTarget) return;
        setCanceling(true);
        try {
            await cancel(cancelTarget.id);
            setCancelTarget(null);
        } finally {
            setCanceling(false);
        }
    };

    const handleDelete = async () => {
        if (!deleteTarget) return;
        setDeleting(true);
        try {
            await remove(deleteTarget.id);
            setDeleteTarget(null);
        } finally {
            setDeleting(false);
        }
    };

    if (jobsLoading && jobs.length === 0) return <ExportListSkeleton className={className} />;
    if (jobsError && jobs.length === 0) return <ReportErrorState message={jobsError} onRetry={() => loadJobs()} className={className} />;
    if (jobsEmpty) return <ExportEmptyState onCreate={onCreate} className={className} />;

    return (
        <div className={`rpt-export-list ${className}`.trim()}>
            <div className="rpt-export-list__toolbar">
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={() => loadJobs()}>
                    <RefreshCw size={14} />
                    <span>Refresh</span>
                </button>
            </div>
            <div className="rpt-export-list__items">
                {jobs.map((job) => (
                    <ExportJobRow
                        key={job.id}
                        job={job}
                        onView={(target) => setSelectedJob(target)}
                        onDownload={(target, fileName) => download(target.id, fileName)}
                        onCancel={(target) => setCancelTarget(target)}
                        onDelete={(target) => setDeleteTarget(target)}
                        downloadLoading={downloadLoading}
                    />
                ))}
            </div>
            <ExportJobDetailDrawer
                open={Boolean(selectedJob)}
                job={selectedJob}
                onClose={() => setSelectedJob(null)}
                onDownload={(target, fileName) => download(target.id, fileName)}
                downloadLoading={downloadLoading}
            />
            <ExportCancelDialog
                open={Boolean(cancelTarget)}
                job={cancelTarget}
                loading={canceling}
                onConfirm={handleCancel}
                onCancel={() => setCancelTarget(null)}
            />
            <ExportDeleteDialog
                open={Boolean(deleteTarget)}
                job={deleteTarget}
                loading={deleting}
                onConfirm={handleDelete}
                onCancel={() => setDeleteTarget(null)}
            />
        </div>
    );
};

export default ExportJobList;