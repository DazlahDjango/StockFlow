// frontend/src/components/reporting/common/StatusPill.tsx

import type { ReactNode } from "react";

export interface StatusPillProps {
    label: string;
    tone?: "neutral" | "success" | "warning" | "danger" | "info" | "violet";
    icon?: ReactNode;
    className?: string;
    size?: "sm" | "md";
}

const StatusPill = ({ label, tone = "neutral", icon, className = "", size = "sm" }: StatusPillProps) => (
    <span className={`rpt-pill rpt-pill--${tone} rpt-pill--${size} ${className}`.trim()}>
        {icon && <span className="rpt-pill__icon">{icon}</span>}
        <span className="rpt-pill__label">{label}</span>
    </span>
);

export default StatusPill;