// frontend/src/components/reporting/detail/SalesReservationsByStatusChart.tsx

import SalesPipelineColumn from "./SalesPipelineColumn";

export interface SalesReservationsByStatusChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const SalesReservationsByStatusChart = ({ rows, loading = false, className = "" }: SalesReservationsByStatusChartProps) => (
    <SalesPipelineColumn title="Reservations" rows={rows} loading={loading} className={className} />
);

export default SalesReservationsByStatusChart;