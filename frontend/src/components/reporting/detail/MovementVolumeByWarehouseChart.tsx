// frontend/src/components/reporting/detail/MovementVolumeByWarehouseChart.tsx

import { useMemo } from "react";
import BarChartPanel from "../charts/BarChartPanel";

export interface MovementVolumeByWarehouseChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const MovementVolumeByWarehouseChart = ({ rows, loading = false, className = "" }: MovementVolumeByWarehouseChartProps) => {
    const series = useMemo(() => rows.map((row) => ({
        warehouse: `WH ${String(row["warehouse_id"] ?? "")}`,
        inbound: Number(row["inbound"] ?? 0),
        outbound: Number(row["outbound"] ?? 0),
    })), [rows]);
    return (
        <div className={`rpt-movement-chart ${className}`.trim()}>
            <h4 className="rpt-movement-chart__title">Volume by warehouse</h4>
            <BarChartPanel
                data={series}
                series={[
                    { key: "inbound", label: "Inbound", color: "var(--sf-success)" },
                    { key: "outbound", label: "Outbound", color: "var(--sf-warning)" },
                ]}
                xKey="warehouse"
                height={220}
                emptyMessage="No warehouse movement data."
            />
        </div>
    );
};

export default MovementVolumeByWarehouseChart;