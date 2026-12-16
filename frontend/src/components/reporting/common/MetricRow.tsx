// frontend/src/components/reporting/common/MetricRow.tsx

import type { ReactNode } from "react";

export interface MetricRowProps {
    label: string;
    value: ReactNode;
    hint?: string;
    tone?: "neutral" | "positive" | "negative" | "warning";
    className?: string;
}

const MetricRow = ({ label, value, hint, tone = "neutral", className = "" }: MetricRowProps) => (
    <div className={`rpt-metric-row rpt-metric-row--${tone} ${className}`.trim()}>
        <span className="rpt-metric-row__label">{label}</span>
        <span className="rpt-metric-row__value">{value}</span>
        {hint && <span className="rpt-metric-row__hint">{hint}</span>}
    </div>
);

export default MetricRow;