import type { ReactNode } from "react";
import { LuCircleHelp } from "react-icons/lu";

type EmptyStateProps = {
    title: string;
    description?: string;
    action?: ReactNode;
    icon?: ReactNode;
};

export const EmptyState = ({ title, description, action, icon }: EmptyStateProps) => {
    return (
        <div className="sf-empty">
            <div className="sf-empty__icon" aria-hidden="true">{icon ?? <LuCircleHelp size={24} />}</div>
            <h3 className="sf-empty__title">{title}</h3>
            {description ? <p className="sf-empty__description">{description}</p> : null}
            {action ? <div className="sf-empty__action">{action}</div> : null}
        </div>
    );
};