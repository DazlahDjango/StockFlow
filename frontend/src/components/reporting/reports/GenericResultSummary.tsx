// frontend/src/components/reporting/reports/GenericResultSummary.tsx

import MetricRow from "../common/MetricRow";
import { formatNumber } from "@/utils/reporting";

export interface GenericResultSummaryProps {
    data: Record<string, unknown>;
    excludeKeys?: string[];
    className?: string;
}

const isNumeric = (value: unknown): boolean => typeof value === "number";

const GenericResultSummary = ({ data, excludeKeys = [], className = "" }: GenericResultSummaryProps) => {
    const entries = Object.entries(data).filter(([key, value]) => {
        if (excludeKeys.includes(key)) return false;
        if (value === null || value === undefined) return false;
        if (Array.isArray(value)) return false;
        if (typeof value === "object") return false;
        return true;
    });

    if (entries.length === 0) return <p className="rpt-generic-summary__empty">No summary fields available.</p>;

    return (
        <div className={`rpt-generic-summary ${className}`.trim()}>
            {entries.map(([key, value]) => (
                <MetricRow
                    key={key}
                    label={key.replace(/_/g, " ")}
                    value={isNumeric(value) ? formatNumber(value as number) : String(value)}
                />
            ))}
        </div>
    );
};

export default GenericResultSummary;