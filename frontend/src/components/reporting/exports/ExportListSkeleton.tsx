// frontend/src/components/reporting/exports/ExportListSkeleton.tsx

import ReportSkeleton from "../common/ReportSkeleton";

export interface ExportListSkeletonProps {
    rows?: number;
    className?: string;
}

const ExportListSkeleton = ({ rows = 4, className = "" }: ExportListSkeletonProps) => (
    <div className={`rpt-export-skeleton ${className}`.trim()}>
        {Array.from({ length: rows }).map((_, index) => (
            <div key={index} className="rpt-export-skeleton__row">
                <ReportSkeleton variant="card" />
            </div>
        ))}
    </div>
);

export default ExportListSkeleton;