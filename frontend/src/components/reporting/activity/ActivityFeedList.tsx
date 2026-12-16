// frontend/src/components/reporting/activity/ActivityFeedList.tsx

import { useState } from "react";
import { RefreshCw } from "lucide-react";
import ActivityFeedRow from "./ActivityFeedRow";
import ActivityFeedFilters from "./ActivityFeedFilters";
import ActivityFeedDetailDrawer from "./ActivityFeedDetailDrawer";
import ActivityFeedEmptyState from "./ActivityFeedEmptyState";
import ActivityFeedMarkAllReadButton from "./ActivityFeedMarkAllReadButton";
import ActivityFeedSkeleton from "./ActivityFeedSkeleton";
import ReportErrorState from "../common/ReportErrorState";
import PaginationBar from "../common/PaginationBar";
import { useRecentActivity } from "@/hooks/reporting/useRecentActivity";
import type { ActivityFeedFilterValues } from "./ActivityFeedFilters";
import type { RecentActivityRow } from "@/types/reporting";

export interface ActivityFeedListProps {
    slug: string;
    limit?: number;
    autoLoad?: boolean;
    page?: number;
    pages?: number;
    totalCount?: number;
    onPageChange?: (page: number) => void;
    className?: string;
}

const ActivityFeedList = ({ slug, limit = 20, autoLoad = true, page, pages, totalCount, onPageChange, className = "" }: ActivityFeedListProps) => {
    const { items, unreadCount, loading, error, load } = useRecentActivity({ slug, limit, autoLoad });
    const [filters, setFilters] = useState<ActivityFeedFilterValues>({});
    const [selectedEntry, setSelectedEntry] = useState<RecentActivityRow | null>(null);

    const filteredItems = items.filter((item) => {
        if (filters.source && item.source !== filters.source) return false;
        if (filters.action && !item.action.toLowerCase().includes(filters.action.toLowerCase())) return false;
        if (filters.targetType && item.target_type !== filters.targetType) return false;
        if (filters.targetId && item.target_id !== filters.targetId) return false;
        if (filters.isRead !== undefined && item.is_read !== filters.isRead) return false;
        return true;
    });

    const hasFilters = Object.values(filters).filter((v) => v !== undefined && v !== "").length > 0;

    if (loading && items.length === 0) return <ActivityFeedSkeleton className={className} />;
    if (error && items.length === 0) return <ReportErrorState message={error} onRetry={() => load(limit)} className={className} />;

    return (
        <div className={`rpt-activity-feed ${className}`.trim()}>
            <div className="rpt-activity-feed__toolbar">
                <ActivityFeedMarkAllReadButton onClick={() => undefined} unreadCount={unreadCount} />
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={() => load(limit)}>
                    <RefreshCw size={14} />
                    <span>Refresh</span>
                </button>
            </div>
            <ActivityFeedFilters
                values={filters}
                onChange={setFilters}
                onClear={() => setFilters({})}
            />
            {filteredItems.length === 0 ? (
                <ActivityFeedEmptyState hasFilters={hasFilters} onClear={() => setFilters({})} />
            ) : (
                <div className="rpt-activity-feed__list">
                    {filteredItems.map((entry) => (
                        <ActivityFeedRow
                            key={entry.id}
                            entry={entry}
                            onView={(target) => setSelectedEntry(target)}
                        />
                    ))}
                </div>
            )}
            {typeof page === "number" && typeof pages === "number" && pages > 1 && onPageChange && (
                <PaginationBar page={page} pages={pages} totalCount={totalCount} onPageChange={onPageChange} />
            )}
            <ActivityFeedDetailDrawer
                open={Boolean(selectedEntry)}
                entry={selectedEntry}
                onClose={() => setSelectedEntry(null)}
            />
        </div>
    );
};

export default ActivityFeedList;