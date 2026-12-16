// frontend/src/types/reporting/recentActivity.types.ts

export interface RecentActivityRow {
    id: string;
    source: string;
    action: string;
    target_type: string;
    target_id: string;
    actor_id: string | null;
    occurred_at: string | null;
    summary: string;
    is_read: boolean;
}

export interface RecentActivityData {
    rows: RecentActivityRow[];
}