// frontend/src/components/reporting/common/ReportEmptyState.tsx

import { LuInbox } from "react-icons/lu";
import type { ReactNode } from "react";

export interface ReportEmptyStateProps {
    title?: string;
    description?: string;
    icon?: ReactNode;
    action?: ReactNode;
    className?: string;
    compact?: boolean;
}

const ReportEmptyState = ({ title = "No data", description, icon, action, className = "", compact = false }: ReportEmptyStateProps) => (
    <div className={`rpt-empty ${compact ? "rpt-empty--compact" : ""} ${className}`.trim()}>
        <div className="rpt-empty__icon">{icon ?? <LuInbox size={28} />}</div>
        <p className="rpt-empty__title">{title}</p>
        {description && <p className="rpt-empty__description">{description}</p>}
        {action && <div className="rpt-empty__action">{action}</div>}
    </div>
);

export default ReportEmptyState;