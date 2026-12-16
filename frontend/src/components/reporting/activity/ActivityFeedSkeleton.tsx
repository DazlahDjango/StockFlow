// frontend/src/components/reporting/activity/ActivityFeedSkeleton.tsx

import ReportSkeleton from "../common/ReportSkeleton";

export interface ActivityFeedSkeletonProps {
    rows?: number;
    className?: string;
}

const ActivityFeedSkeleton = ({ rows = 5, className = "" }: ActivityFeedSkeletonProps) => (
    <div className={`rpt-activity-skeleton ${className}`.trim()}>
        {Array.from({ length: rows }).map((_, index) => (
            <div key={index} className="rpt-activity-skeleton__row">
                <ReportSkeleton variant="card" />
            </div>
        ))}
    </div>
);

export default ActivityFeedSkeleton;