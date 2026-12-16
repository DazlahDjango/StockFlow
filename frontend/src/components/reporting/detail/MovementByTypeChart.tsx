// frontend/src/components/reporting/detail/MovementByTypeChart.tsx

import HorizontalBarPanel from "../charts/HorizontalBarPanel";
import type { HorizontalBarItem } from "../charts/HorizontalBarPanel";

export interface MovementByTypeChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const MovementByTypeChart = ({ rows, loading = false, className = "" }: MovementByTypeChartProps) => {
    const items: HorizontalBarItem[] = rows.map((row, index) => ({
        key: String(row["movement_type"] ?? index),
        label: String(row["movement_type"] ?? "Unknown"),
        value: Number(row["total_quantity"] ?? 0),
    }));
    return (
        <div className={`rpt-movement-chart ${className}`.trim()}>
            <h4 className="rpt-movement-chart__title">By movement type</h4>
            <HorizontalBarPanel items={items} loading={loading} emptyMessage="No movement type data." />
        </div>
    );
};

export default MovementByTypeChart;