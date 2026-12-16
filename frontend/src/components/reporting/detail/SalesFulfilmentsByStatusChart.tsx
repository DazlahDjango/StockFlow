// frontend/src/components/reporting/detail/SalesFulfilmentsByStatusChart.tsx

import SalesPipelineColumn from "./SalesPipelineColumn";

export interface SalesFulfilmentsByStatusChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const SalesFulfilmentsByStatusChart = ({ rows, loading = false, className = "" }: SalesFulfilmentsByStatusChartProps) => (
    <SalesPipelineColumn title="Fulfilments" rows={rows} loading={loading} className={className} />
);

export default SalesFulfilmentsByStatusChart;