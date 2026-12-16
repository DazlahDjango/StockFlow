// frontend/src/components/reporting/activity/ActivityFeedSourceBadge.tsx

import StatusPill from "../common/StatusPill";

export interface ActivityFeedSourceBadgeProps {
    source: string;
    className?: string;
}

const SOURCE_LABELS: Record<string, string> = {
    accounts: "Accounts",
    tenants: "Tenants",
    catalog: "Catalog",
    warehouse: "Warehouse",
    suppliers: "Suppliers",
    procurement: "Procurement",
    inventory: "Inventory",
    sales: "Sales",
    reporting: "Reporting",
};

const ActivityFeedSourceBadge = ({ source, className = "" }: ActivityFeedSourceBadgeProps) => (
    <StatusPill label={SOURCE_LABELS[source] ?? source} tone="info" className={className} />
);

export default ActivityFeedSourceBadge;