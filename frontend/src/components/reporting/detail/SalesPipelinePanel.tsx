// frontend/src/components/reporting/detail/SalesPipelinePanel.tsx

import ReportPanel from "../common/ReportPanel";
import SalesOrdersByStatusChart from "./SalesOrdersByStatusChart";
import SalesFulfilmentsByStatusChart from "./SalesFulfilmentsByStatusChart";
import SalesDispatchesByStatusChart from "./SalesDispatchesByStatusChart";
import SalesReturnsByStatusChart from "./SalesReturnsByStatusChart";
import SalesReservationsByStatusChart from "./SalesReservationsByStatusChart";
import type { SalesPipelineData } from "@/types/reporting";

export interface SalesPipelinePanelProps {
    data: SalesPipelineData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    className?: string;
}

const SalesPipelinePanel = ({ data, loading = false, error = null, onRetry, className = "" }: SalesPipelinePanelProps) => (
    <ReportPanel
        title="Sales pipeline"
        subtitle="Status distribution across orders, fulfilments, dispatches, returns and reservations"
        loading={loading}
        error={error}
        onRetry={onRetry}
        empty={!data && !loading}
        emptyMessage="No sales pipeline data available."
        className={`rpt-dashboard-panel ${className}`.trim()}
    >
        {data && (
            <div className="rpt-sales-pipeline">
                <SalesOrdersByStatusChart rows={data.orders_by_status} />
                <SalesFulfilmentsByStatusChart rows={data.fulfilments_by_status} />
                <SalesDispatchesByStatusChart rows={data.dispatches_by_status} />
                <SalesReturnsByStatusChart rows={data.returns_by_status} />
                <SalesReservationsByStatusChart rows={data.reservations_by_status} />
            </div>
        )}
    </ReportPanel>
);

export default SalesPipelinePanel;