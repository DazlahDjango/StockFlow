// frontend/src/components/reporting/dashboard/DashboardSkeleton.tsx

import ReportPanel from "../common/ReportPanel";
import ReportSkeleton from "../common/ReportSkeleton";

export interface DashboardSkeletonProps {
    className?: string;
}

const DashboardSkeleton = ({ className = "" }: DashboardSkeletonProps) => (
    <div className={`rpt-dashboard-skeleton ${className}`.trim()}>
        <div className="rpt-dashboard-skeleton__kpis">
            {Array.from({ length: 6 }).map((_, index) => (
                <div key={index} className="rpt-dashboard-skeleton__kpi">
                    <ReportSkeleton variant="card" />
                </div>
            ))}
        </div>
        <div className="rpt-dashboard-skeleton__panels">
            <div className="rpt-dashboard-skeleton__panel rpt-dashboard-skeleton__panel--wide">
                <ReportPanel title="" loading />
            </div>
            <div className="rpt-dashboard-skeleton__panel">
                <ReportPanel title="" loading />
            </div>
        </div>
        <div className="rpt-dashboard-skeleton__row">
            {Array.from({ length: 4 }).map((_, index) => (
                <ReportPanel key={index} title="" loading />
            ))}
        </div>
    </div>
);

export default DashboardSkeleton;