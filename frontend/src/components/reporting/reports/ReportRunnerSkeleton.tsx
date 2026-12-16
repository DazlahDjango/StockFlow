// frontend/src/components/reporting/reports/ReportRunnerSkeleton.tsx

import ReportPanel from "../common/ReportPanel";
import ReportSkeleton from "../common/ReportSkeleton";

export interface ReportRunnerSkeletonProps {
    className?: string;
}

const ReportRunnerSkeleton = ({ className = "" }: ReportRunnerSkeletonProps) => (
    <div className={`rpt-runner-skeleton ${className}`.trim()}>
        <ReportSkeleton variant="text" lines={2} />
        <ReportPanel title="" loading />
    </div>
);

export default ReportRunnerSkeleton;