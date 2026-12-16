// frontend/src/components/reporting/dashboard/RecentActivityRow.tsx

import { Activity, User, Package, ShoppingCart, Warehouse, Truck } from "lucide-react";
import { formatRelativeTime } from "@/utils/reporting";
import type { RecentActivityRow as RecentActivityRowType } from "@/types/reporting";

export interface RecentActivityRowProps {
    row: RecentActivityRowType;
    onClick?: () => void;
    className?: string;
}

const SOURCE_ICONS: Record<string, React.ReactNode> = {
    accounts: <User size={14} />,
    catalog: <Package size={14} />,
    inventory: <Package size={14} />,
    procurement: <ShoppingCart size={14} />,
    sales: <Activity size={14} />,
    suppliers: <Truck size={14} />,
    warehouse: <Warehouse size={14} />,
};

const RecentActivityRow = ({ row, onClick, className = "" }: RecentActivityRowProps) => {
    const Tag = onClick ? "button" : "div";
    const icon = SOURCE_ICONS[row.source] ?? <Activity size={14} />;
    return (
        <Tag
            type={onClick ? "button" : undefined}
            className={`rpt-activity-row ${!row.is_read ? "rpt-activity-row--unread" : ""} ${onClick ? "rpt-activity-row--clickable" : ""} ${className}`.trim()}
            onClick={onClick}
        >
            <span className="rpt-activity-row__icon">{icon}</span>
            <div className="rpt-activity-row__main">
                <span className="rpt-activity-row__action">{row.action}</span>
                {row.summary && <span className="rpt-activity-row__summary">{row.summary}</span>}
            </div>
            <span className="rpt-activity-row__time">{formatRelativeTime(row.occurred_at)}</span>
        </Tag>
    );
};

export default RecentActivityRow;