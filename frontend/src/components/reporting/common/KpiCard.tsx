// frontend/src/components/reporting/common/KpiCard.tsx

import { LuInfo } from "react-icons/lu";
import type { ReactNode } from "react";
import DeltaBadge from "./DeltaBadge";

export interface KpiCardProps {
    label: string;
    value: string;
    hint?: string;
    delta?: number | null;
    deltaLabel?: string;
    icon?: ReactNode;
    tone?: "neutral" | "positive" | "negative" | "warning";
    loading?: boolean;
    onClick?: () => void;
    className?: string;
}

const KpiCard = ({ label, value, hint, delta, deltaLabel, icon, tone = "neutral", loading = false, onClick, className = "" }: KpiCardProps) => {
    const Tag = onClick ? "button" : "div";
    return (
        <Tag
            type={onClick ? "button" : undefined}
            className={`rpt-kpi rpt-kpi--${tone} ${onClick ? "rpt-kpi--clickable" : ""} ${className}`.trim()}
            onClick={onClick}
        >
            <div className="rpt-kpi__top">
                <span className="rpt-kpi__label">{label}</span>
                {icon && <span className="rpt-kpi__icon">{icon}</span>}
            </div>
            {loading ? (
                <div className="rpt-kpi__value rpt-skeleton__line rpt-skeleton__line--md" aria-hidden="true" />
            ) : (
                <span className="rpt-kpi__value">{value}</span>
            )}
            <div className="rpt-kpi__bottom">
                {delta !== undefined && <DeltaBadge value={delta} label={deltaLabel} />}
                {hint && (
                    <span className="rpt-kpi__hint" title={hint}>
                        <LuInfo size={12} />
                        <span>{hint}</span>
                    </span>
                )}
            </div>
        </Tag>
    );
};

export default KpiCard;