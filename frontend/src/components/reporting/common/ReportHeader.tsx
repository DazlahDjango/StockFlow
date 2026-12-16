// frontend/src/components/reporting/common/ReportHeader.tsx

import type { ReactNode } from "react";

export interface ReportHeaderProps {
    title: string;
    subtitle?: string;
    badge?: ReactNode;
    actions?: ReactNode;
    className?: string;
}

const ReportHeader = ({ title, subtitle, badge, actions, className = "" }: ReportHeaderProps) => (
    <header className={`rpt-header ${className}`.trim()}>
        <div className="rpt-header__left">
            <div className="rpt-header__title-row">
                <h2 className="rpt-header__title">{title}</h2>
                {badge && <div className="rpt-header__badge">{badge}</div>}
            </div>
            {subtitle && <p className="rpt-header__subtitle">{subtitle}</p>}
        </div>
        {actions && <div className="rpt-header__actions">{actions}</div>}
    </header>
);

export default ReportHeader;