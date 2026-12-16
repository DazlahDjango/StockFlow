// frontend/src/components/reporting/common/StatTile.tsx

import type { ReactNode } from "react";

export interface StatTileProps {
    label: string;
    value: string;
    hint?: string;
    tone?: "neutral" | "positive" | "negative" | "warning";
    icon?: ReactNode;
    className?: string;
}

const StatTile = ({ label, value, hint, tone = "neutral", icon, className = "" }: StatTileProps) => (
    <div className={`rpt-stat-tile rpt-stat-tile--${tone} ${className}`.trim()}>
        <div className="rpt-stat-tile__top">
            <span className="rpt-stat-tile__label">{label}</span>
            {icon && <span className="rpt-stat-tile__icon">{icon}</span>}
        </div>
        <span className="rpt-stat-tile__value">{value}</span>
        {hint && <span className="rpt-stat-tile__hint">{hint}</span>}
    </div>
);

export default StatTile;