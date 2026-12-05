// frontend/src/components/catalog/common/CatalogEmptyState.tsx

import type { ReactNode } from "react";
import { PackageOpen } from "lucide-react";

export interface CatalogEmptyStateProps {
    title: string;
    description: string;
    icon?: ReactNode;
    action?: ReactNode;
    className?: string;
}

export const CatalogEmptyState = ({
    title,
    description,
    icon = <PackageOpen size={48} className="cat-empty-icon" />,
    action,
    className = "",
}: CatalogEmptyStateProps) => {
    return (
        <div className={`cat-empty-state ${className}`.trim()}>
            <div className="cat-empty-icon-wrapper">
                {icon}
            </div>
            <h3 className="cat-empty-title">{title}</h3>
            <p className="cat-empty-description">{description}</p>
            {action && <div className="cat-empty-action">{action}</div>}
        </div>
    );
};

export default CatalogEmptyState;