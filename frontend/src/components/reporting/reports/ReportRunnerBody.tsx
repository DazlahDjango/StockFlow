// frontend/src/components/reporting/reports/ReportRunnerBody.tsx

import ReportResultRenderer from "./ReportResultRenderer";
import ReportErrorState from "../common/ReportErrorState";
import ReportSkeleton from "../common/ReportSkeleton";
import type { ReportMeta } from "@/types/reporting";

export interface ReportRunnerBodyProps {
    reportKey: string;
    result: unknown;
    meta?: ReportMeta | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    className?: string;
}

const ReportRunnerBody = ({ reportKey, result, meta, loading = false, error = null, onRetry, className = "" }: ReportRunnerBodyProps) => {
    if (loading) return <ReportSkeleton variant="table" lines={6} className={className} />;
    if (error) return <ReportErrorState message={error} onRetry={onRetry} className={className} />;
    return (
        <div className={`rpt-runner-body ${className}`.trim()}>
            <ReportResultRenderer reportKey={reportKey} result={result} />
            {meta && (
                <footer className="rpt-runner-body__meta">
                    <span>Duration: {meta.duration_ms} ms</span>
                    {meta.category && <span>Category: {meta.category}</span>}
                </footer>
            )}
        </div>
    );
};

export default ReportRunnerBody;