// frontend/src/components/reporting/detail/SalesOrdersByStatusChart.tsx

import SalesPipelineColumn from "./SalesPipelineColumn";

export interface SalesOrdersByStatusChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const SalesOrdersByStatusChart = ({ rows, loading = false, className = "" }: SalesOrdersByStatusChartProps) => (
    <SalesPipelineColumn title="Orders" rows={rows} loading={loading} className={className} />
);

export default SalesOrdersByStatusChart;