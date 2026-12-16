// frontend/src/components/reporting/detail/SalesReturnsByStatusChart.tsx

import SalesPipelineColumn from "./SalesPipelineColumn";

export interface SalesReturnsByStatusChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const SalesReturnsByStatusChart = ({ rows, loading = false, className = "" }: SalesReturnsByStatusChartProps) => (
    <SalesPipelineColumn title="Returns" rows={rows} loading={loading} className={className} />
);

export default SalesReturnsByStatusChart;