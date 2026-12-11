// frontend/src/components/sales/common/SalesEmptyState.tsx

import { Inbox } from "lucide-react";
import type { ReactNode } from "react";

interface SalesEmptyStateProps {
    title?: string;
    description?: string;
    icon?: ReactNode;
    action?: ReactNode;
    className?: string;
}

export const SalesEmptyState = ({ title = "No data found", description = "There are no records to display at this time.", icon, action, className = "" }: SalesEmptyStateProps) => {
    return (
        <div className={`sls-empty-state ${className}`}>
            <div className="sls-empty-icon">{icon || <Inbox size={48} strokeWidth={1} />}</div>
            <h3 className="sls-empty-title">{title}</h3>
            <p className="sls-empty-desc">{description}</p>
            {action && <div className="sls-empty-action">{action}</div>}
        </div>
    );
};

export default SalesEmptyState;