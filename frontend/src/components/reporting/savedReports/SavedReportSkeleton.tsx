// frontend/src/components/reporting/savedReports/SavedReportSkeleton.tsx

import ReportSkeleton from "../common/ReportSkeleton";

export interface SavedReportSkeletonProps {
    rows?: number;
    className?: string;
}

const SavedReportSkeleton = ({ rows = 3, className = "" }: SavedReportSkeletonProps) => (
    <div className={`rpt-saved-skeleton ${className}`.trim()}>
        {Array.from({ length: rows }).map((_, index) => (
            <div key={index} className="rpt-saved-skeleton__row">
                <ReportSkeleton variant="card" />
            </div>
        ))}
    </div>
);

export default SavedReportSkeleton;