// frontend/src/components/reporting/activity/ActivityFeedRow.tsx

import { Eye } from "lucide-react";
import ActivityFeedSourceBadge from "./ActivityFeedSourceBadge";
import ActivityFeedActionIcon from "./ActivityFeedActionIcon";
import { formatRelativeTime, formatDateTime } from "@/utils/reporting";
import type { RecentActivityRow } from "@/types/reporting";

export interface ActivityFeedRowProps {
    entry: RecentActivityRow;
    onView?: (entry: RecentActivityRow) => void;
    onMarkRead?: (entry: RecentActivityRow) => void;
    className?: string;
}

const ActivityFeedRow = ({ entry, onView, onMarkRead, className = "" }: ActivityFeedRowProps) => (
    <div className={`rpt-activity-feed-row ${!entry.is_read ? "rpt-activity-feed-row--unread" : ""} ${className}`.trim()}>
        <span className="rpt-activity-feed-row__icon">
            <ActivityFeedActionIcon source={entry.source} action={entry.action} />
        </span>
        <div className="rpt-activity-feed-row__main">
            <div className="rpt-activity-feed-row__title-row">
                <span className="rpt-activity-feed-row__action">{entry.action}</span>
                <ActivityFeedSourceBadge source={entry.source} />
            </div>
            {entry.summary && <p className="rpt-activity-feed-row__summary">{entry.summary}</p>}
            <div className="rpt-activity-feed-row__meta">
                <span>{entry.target_type}</span>
                <span>#{entry.target_id}</span>
                <span title={formatDateTime(entry.occurred_at)}>{formatRelativeTime(entry.occurred_at)}</span>
            </div>
        </div>
        <div className="rpt-activity-feed-row__actions">
            {onMarkRead && !entry.is_read && (
                <button type="button" className="rpt-icon-btn" onClick={() => onMarkRead(entry)} aria-label="Mark as read">
                    <Eye size={16} />
                </button>
            )}
            {onView && (
                <button type="button" className="rpt-icon-btn" onClick={() => onView(entry)} aria-label="View entry details">
                    <Eye size={16} />
                </button>
            )}
        </div>
    </div>
);

export default ActivityFeedRow;