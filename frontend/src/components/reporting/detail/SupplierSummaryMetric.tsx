// frontend/src/components/reporting/detail/SupplierSummaryMetric.tsx

import MetricRow from "../common/MetricRow";
import { formatNumber } from "@/utils/reporting";

export interface SupplierSummaryMetricProps {
    label: string;
    data: Record<string, unknown> | null;
    field: string;
    hint?: string;
    tone?: "neutral" | "positive" | "negative" | "warning";
    className?: string;
}

const SupplierSummaryMetric = ({ label, data, field, hint, tone = "neutral", className = "" }: SupplierSummaryMetricProps) => {
    const raw = data ? data[field] : null;
    const value = typeof raw === "number" ? formatNumber(raw) : raw !== null && raw !== undefined ? String(raw) : "0";
    return <MetricRow label={label} value={value} hint={hint} tone={tone} className={className} />;
};

export default SupplierSummaryMetric;