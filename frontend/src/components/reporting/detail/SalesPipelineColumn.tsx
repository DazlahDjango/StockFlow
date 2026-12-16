// frontend/src/components/reporting/detail/SalesPipelineColumn.tsx

import StatusPill from "../common/StatusPill";
import { formatNumber } from "@/utils/reporting";

export interface SalesPipelineColumnProps {
    title: string;
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const toCount = (value: unknown): number => {
    if (typeof value === "number") return value;
    if (typeof value === "string") {
        const parsed = Number(value);
        return Number.isFinite(parsed) ? parsed : 0;
    }
    return 0;
};

const SalesPipelineColumn = ({ title, rows, loading = false, className = "" }: SalesPipelineColumnProps) => (
    <div className={`rpt-pipeline-column ${className}`.trim()}>
        <h4 className="rpt-pipeline-column__title">{title}</h4>
        {loading ? (
            <p className="rpt-pipeline-column__loading">Loading…</p>
        ) : rows.length === 0 ? (
            <p className="rpt-pipeline-column__empty">No data</p>
        ) : (
            <ul className="rpt-pipeline-column__list">
                {rows.map((row, index) => {
                    const status = String(row["status"] ?? "unknown");
                    return (
                        <li key={`${status}-${index}`} className="rpt-pipeline-column__item">
                            <StatusPill label={status} tone="neutral" />
                            <span className="rpt-pipeline-column__count">{formatNumber(toCount(row["count"]))}</span>
                        </li>
                    );
                })}
            </ul>
        )}
    </div>
);

export default SalesPipelineColumn;