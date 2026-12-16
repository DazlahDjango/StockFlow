// frontend/src/components/reporting/common/DeltaBadge.tsx

import { LuTrendingUp, LuTrendingDown, LuMinus } from "react-icons/lu";

export interface DeltaBadgeProps {
    value: number | null | undefined;
    direction?: "up" | "down" | "flat";
    suffix?: string;
    label?: string;
    className?: string;
}

const DeltaBadge = ({ value, direction, suffix = "%", label, className = "" }: DeltaBadgeProps) => {
    const resolvedDirection = direction ?? (value === null || value === undefined || value === 0 ? "flat" : value > 0 ? "up" : "down");
    const icon = resolvedDirection === "up" ? <LuTrendingUp size={12} /> : resolvedDirection === "down" ? <LuTrendingDown size={12} /> : <LuMinus size={12} />;
    const displayValue = value === null || value === undefined ? "—" : `${value > 0 ? "+" : ""}${value.toFixed(1)}${suffix}`;
    return (
        <span className={`rpt-delta rpt-delta--${resolvedDirection} ${className}`.trim()}>
            <span className="rpt-delta__icon">{icon}</span>
            <span className="rpt-delta__value">{displayValue}</span>
            {label && <span className="rpt-delta__label">{label}</span>}
        </span>
    );
};

export default DeltaBadge;