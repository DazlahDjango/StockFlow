// frontend/src/components/reporting/detail/MovementByDirectionChart.tsx

import DonutChartPanel from "../charts/DonutChartPanel";
import type { DonutSlice } from "../charts/DonutChartPanel";

export interface MovementByDirectionChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const DIRECTION_COLORS: Record<string, string> = {
    in: "var(--sf-success)",
    out: "var(--sf-warning)",
    neutral: "var(--sf-text-muted)",
};

const MovementByDirectionChart = ({ rows, loading = false, className = "" }: MovementByDirectionChartProps) => {
    const slices: DonutSlice[] = rows.map((row, index) => ({
        key: String(row["direction"] ?? index),
        label: String(row["direction"] ?? "Unknown"),
        value: Number(row["total_quantity"] ?? 0),
        color: DIRECTION_COLORS[String(row["direction"] ?? "")] ?? "var(--sf-primary)",
    }));
    return (
        <div className={`rpt-movement-chart ${className}`.trim()}>
            <h4 className="rpt-movement-chart__title">By direction</h4>
            <DonutChartPanel slices={slices} loading={loading} height={200} emptyMessage="No direction data." />
        </div>
    );
};

export default MovementByDirectionChart;