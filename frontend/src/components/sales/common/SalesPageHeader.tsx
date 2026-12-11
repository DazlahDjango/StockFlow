// frontend/src/components/sales/common/SalesPageHeader.tsx

import type { ReactNode } from "react";

interface SalesPageHeaderProps {
    title: string;
    description?: string;
    actions?: ReactNode;
    breadcrumbs?: ReactNode;
}

export const SalesPageHeader = ({ title, description, actions, breadcrumbs }: SalesPageHeaderProps) => {
    return (
        <div className="sls-page-header">
            <div className="sls-page-header-content">
                {breadcrumbs && <div className="sls-page-breadcrumbs">{breadcrumbs}</div>}
                <h1 className="sls-page-title">{title}</h1>
                {description && <p className="sls-page-desc">{description}</p>}
            </div>
            {actions && <div className="sls-page-actions">{actions}</div>}
        </div>
    );
};

export default SalesPageHeader;