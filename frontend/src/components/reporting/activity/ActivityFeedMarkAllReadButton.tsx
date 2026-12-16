// frontend/src/components/reporting/activity/ActivityFeedMarkAllReadButton.tsx

import { CheckCheck } from "lucide-react";

export interface ActivityFeedMarkAllReadButtonProps {
    onClick: () => void;
    loading?: boolean;
    unreadCount?: number;
    className?: string;
}

const ActivityFeedMarkAllReadButton = ({ onClick, loading = false, unreadCount, className = "" }: ActivityFeedMarkAllReadButtonProps) => (
    <button
        type="button"
        className={`rpt-btn rpt-btn--ghost rpt-btn--sm ${className}`.trim()}
        onClick={onClick}
        disabled={loading || (typeof unreadCount === "number" && unreadCount === 0)}
    >
        <CheckCheck size={14} />
        <span>{loading ? "Marking…" : "Mark all as read"}</span>
    </button>
);

export default ActivityFeedMarkAllReadButton;