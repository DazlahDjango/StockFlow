import React, { type ReactNode } from "react";

interface PageHeaderProps {
    title: string;
    subtitle?: string;
    actions?: ReactNode;
}

export const PageHeader: React.FC<PageHeaderProps> = ({ title, subtitle, actions }) => {
    return (
        <div className="sf-page-header">
            <div className="sf-page-header-info">
                <h1 className="sf-page-title">{title}</h1>
                {subtitle && <p className="sf-page-subtitle">{subtitle}</p>}
            </div>
            {actions && <div className="sf-page-actions">{actions}</div>}
        </div>
    );
};

export default PageHeader;