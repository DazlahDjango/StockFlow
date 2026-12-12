import type { ReactNode } from "react";
import { Inbox } from "lucide-react";

interface ProcurementEmptyStateProps {
    title: string;
    description?: string;
    action?: ReactNode;
    icon?: ReactNode;
    className?: string;
}

export const ProcurementEmptyState = ({ title, description, action, icon, className }: ProcurementEmptyStateProps) => {
    return (
        <div className={`proc-empty ${className ?? ""}`.trim()}>
            <div className="proc-empty__icon">{icon ?? <Inbox size={28} />}</div>
            <h3 className="proc-empty__title">{title}</h3>
            {description ? <p className="proc-empty__description">{description}</p> : null}
            {action ? <div className="proc-empty__action">{action}</div> : null}
        </div>
    );
};

export default ProcurementEmptyState;