// frontend/src/components/reporting/detail/MovementVolumeByDayChart.tsx

import { useMemo } from "react";
import LineChartPanel from "../charts/LineChartPanel";

export interface MovementVolumeByDayChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const MovementVolumeByDayChart = ({ rows, loading = false, className = "" }: MovementVolumeByDayChartProps) => {
    const series = useMemo(() => rows.map((row) => ({
        date: String(row["bucket"] ?? ""),
        inbound: Number(row["inbound"] ?? 0),
        outbound: Number(row["outbound"] ?? 0),
    })), [rows]);
    return (
        <div className={`rpt-movement-chart ${className}`.trim()}>
            <h4 className="rpt-movement-chart__title">Volume by day</h4>
            <LineChartPanel
                data={series}
                series={[
                    { key: "inbound", label: "Inbound", color: "var(--sf-success)" },
                    { key: "outbound", label: "Outbound", color: "var(--sf-warning)" },
                ]}
                xKey="date"
                height={220}
                emptyMessage="No daily movement data."
            />
        </div>
    );
};

export default MovementVolumeByDayChart;