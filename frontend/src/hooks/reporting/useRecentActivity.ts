// frontend/src/hooks/reporting/useRecentActivity.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchRecentActivity, selectRecentActivity, selectRecentActivityError, selectRecentActivityLoading } from "@/store/reporting";
import { formatRelativeTime } from "@/utils/reporting";

export interface UseRecentActivityOptions {
    slug: string;
    limit?: number;
    autoLoad?: boolean;
}

export interface RecentActivityItem extends Record<string, unknown> {
    id: string;
    source: string;
    action: string;
    target_type: string;
    target_id: string;
    actor_id: string | null;
    occurred_at: string | null;
    summary: string;
    is_read: boolean;
    relative_time: string;
}

export const useRecentActivity = (options: UseRecentActivityOptions) => {
    const { slug, limit = 20 } = options;
    const dispatch = useAppDispatch();
    const data = useAppSelector(selectRecentActivity);
    const loading = useAppSelector(selectRecentActivityLoading);
    const error = useAppSelector(selectRecentActivityError);

    const load = useCallback((overrideLimit?: number) => dispatch(fetchRecentActivity({ slug, params: { limit: overrideLimit ?? limit } })), [dispatch, slug, limit]);

    const items = useMemo<RecentActivityItem[]>(() => {
        const rows = data?.rows ?? [];
        return rows.map((row) => ({
            ...row,
            relative_time: formatRelativeTime(row.occurred_at),
        }));
    }, [data]);

    const unreadCount = useMemo(() => items.filter((item) => !item.is_read).length, [items]);

    return { items, unreadCount, raw: data, loading, error, load };
};