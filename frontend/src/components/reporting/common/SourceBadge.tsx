// frontend/src/components/reporting/common/SourceBadge.tsx

import { LuCamera, LuActivity, LuClock } from "react-icons/lu";

export interface SourceBadgeProps {
    source: "snapshot" | "live" | "stale" | string;
    className?: string;
}

const SourceBadge = ({ source, className = "" }: SourceBadgeProps) => {
    const normalized = source.toLowerCase();
    const icon = normalized === "snapshot" ? <LuCamera size={12} /> : normalized === "stale" ? <LuClock size={12} /> : <LuActivity size={12} />;
    const label = normalized === "snapshot" ? "Snapshot" : normalized === "stale" ? "Stale" : "Live";
    const tone = normalized === "snapshot" ? "info" : normalized === "stale" ? "warning" : "success";
    return (
        <span className={`rpt-pill rpt-pill--${tone} rpt-pill--sm rpt-source-badge ${className}`.trim()}>
            <span className="rpt-pill__icon">{icon}</span>
            <span className="rpt-pill__label">{label}</span>
        </span>
    );
};

export default SourceBadge;