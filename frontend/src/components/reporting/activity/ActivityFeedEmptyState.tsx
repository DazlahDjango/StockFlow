// frontend/src/components/reporting/activity/ActivityFeedEmptyState.tsx

import ReportEmptyState from "../common/ReportEmptyState";
import { Activity } from "lucide-react";

export interface ActivityFeedEmptyStateProps {
    hasFilters?: boolean;
    onClear?: () => void;
    className?: string;
}

const ActivityFeedEmptyState = ({ hasFilters = false, onClear, className = "" }: ActivityFeedEmptyStateProps) => (
    <ReportEmptyState
        title={hasFilters ? "No matching activity" : "No activity yet"}
        description={hasFilters ? "Try adjusting or clearing the filters." : "Recent activity from across your workspace will appear here."}
        icon={<Activity size={28} />}
        action={hasFilters && onClear ? (
            <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={onClear}>
                Clear filters
            </button>
        ) : undefined}
        className={className}
    />
);

export default ActivityFeedEmptyState;