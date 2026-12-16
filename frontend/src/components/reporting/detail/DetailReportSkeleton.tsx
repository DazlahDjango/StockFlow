// frontend/src/components/reporting/detail/DetailReportSkeleton.tsx

import ReportPanel from "../common/ReportPanel";
import ReportSkeleton from "../common/ReportSkeleton";

export interface DetailReportSkeletonProps {
    className?: string;
}

const DetailReportSkeleton = ({ className = "" }: DetailReportSkeletonProps) => (
    <div className={`rpt-detail-skeleton ${className}`.trim()}>
        <ReportSkeleton variant="text" lines={2} />
        <div className="rpt-detail-skeleton__grid">
            <ReportPanel title="" loading />
            <ReportPanel title="" loading />
        </div>
        <ReportPanel title="" loading />
    </div>
);

export default DetailReportSkeleton;