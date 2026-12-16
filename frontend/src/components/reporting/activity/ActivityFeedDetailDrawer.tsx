// frontend/src/components/reporting/activity/ActivityFeedDetailDrawer.tsx

import { X } from "lucide-react";
import ActivityFeedSourceBadge from "./ActivityFeedSourceBadge";
import { formatDateTime } from "@/utils/reporting";
import type { RecentActivityRow } from "@/types/reporting";

export interface ActivityFeedDetailDrawerProps {
    open: boolean;
    entry: RecentActivityRow | null;
    onClose: () => void;
    className?: string;
}

const ActivityFeedDetailDrawer = ({ open, entry, onClose, className = "" }: ActivityFeedDetailDrawerProps) => {
    if (!open || !entry) return null;
    return (
        <aside className={`rpt-drawer ${className}`.trim()} role="dialog" aria-modal="true" aria-labelledby="rpt-activity-drawer-title">
            <header className="rpt-drawer__header">
                <h3 id="rpt-activity-drawer-title" className="rpt-drawer__title">Activity detail</h3>
                <button type="button" className="rpt-icon-btn" onClick={onClose} aria-label="Close drawer">
                    <X size={16} />
                </button>
            </header>
            <div className="rpt-drawer__body">
                <div className="rpt-drawer__status">
                    <ActivityFeedSourceBadge source={entry.source} />
                    <span className="rpt-activity-drawer__action">{entry.action}</span>
                </div>
                {entry.summary && <p className="rpt-drawer__description">{entry.summary}</p>}
                <dl className="rpt-detail-list">
                    <div className="rpt-detail-list__row">
                        <dt className="rpt-detail-list__label">Target type</dt>
                        <dd className="rpt-detail-list__value">{entry.target_type}</dd>
                    </div>
                    <div className="rpt-detail-list__row">
                        <dt className="rpt-detail-list__label">Target ID</dt>
                        <dd className="rpt-detail-list__value">{entry.target_id}</dd>
                    </div>
                    <div className="rpt-detail-list__row">
                        <dt className="rpt-detail-list__label">Actor</dt>
                        <dd className="rpt-detail-list__value">{entry.actor_id ?? "System"}</dd>
                    </div>
                    <div className="rpt-detail-list__row">
                        <dt className="rpt-detail-list__label">Occurred</dt>
                        <dd className="rpt-detail-list__value">{formatDateTime(entry.occurred_at)}</dd>
                    </div>
                    <div className="rpt-detail-list__row">
                        <dt className="rpt-detail-list__label">Read</dt>
                        <dd className="rpt-detail-list__value">{entry.is_read ? "Yes" : "No"}</dd>
                    </div>
                </dl>
            </div>
            <footer className="rpt-drawer__footer">
                <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={onClose}>
                    Close
                </button>
            </footer>
        </aside>
    );
};

export default ActivityFeedDetailDrawer;