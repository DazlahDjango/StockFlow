// frontend/src/components/reporting/detail/SalesDispatchesByStatusChart.tsx

import SalesPipelineColumn from "./SalesPipelineColumn";

export interface SalesDispatchesByStatusChartProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const SalesDispatchesByStatusChart = ({ rows, loading = false, className = "" }: SalesDispatchesByStatusChartProps) => (
    <SalesPipelineColumn title="Dispatches" rows={rows} loading={loading} className={className} />
);

export default SalesDispatchesByStatusChart;