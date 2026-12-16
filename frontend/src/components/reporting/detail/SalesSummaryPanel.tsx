// frontend/src/components/reporting/detail/SalesSummaryPanel.tsx

import ReportPanel from "../common/ReportPanel";
import SalesSummaryMetric from "./SalesSummaryMetric";
import type { SalesSummaryData } from "@/types/reporting";

export interface SalesSummaryPanelProps {
    data: SalesSummaryData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    className?: string;
}

const SalesSummaryPanel = ({ data, loading = false, error = null, onRetry, className = "" }: SalesSummaryPanelProps) => {
    const isEmpty = !data;
    return (
        <ReportPanel
            title="Sales summary"
            subtitle="Orders, fulfilment, dispatch and returns overview"
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={isEmpty && !loading}
            emptyMessage="No sales data available."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            {data && (
                <div className="rpt-sales-summary">
                    <div className="rpt-sales-summary__block">
                        <h4 className="rpt-sales-summary__block-title">Orders</h4>
                        <SalesSummaryMetric label="Order count" data={data.orders} field="order_count" />
                        <SalesSummaryMetric label="Total amount" data={data.orders} field="total_amount" />
                        <SalesSummaryMetric label="Total quantity" data={data.orders} field="total_quantity" />
                    </div>
                    <div className="rpt-sales-summary__block">
                        <h4 className="rpt-sales-summary__block-title">Approvals</h4>
                        <SalesSummaryMetric label="Total" data={data.approvals} field="total" />
                        <SalesSummaryMetric label="Pending" data={data.approvals} field="pending" tone="warning" />
                        <SalesSummaryMetric label="Approved" data={data.approvals} field="approved" tone="positive" />
                    </div>
                    <div className="rpt-sales-summary__block">
                        <h4 className="rpt-sales-summary__block-title">Reservations</h4>
                        <SalesSummaryMetric label="Active" data={data.reservations} field="active" />
                        <SalesSummaryMetric label="Consumed" data={data.reservations} field="consumed" />
                        <SalesSummaryMetric label="Expired" data={data.reservations} field="expired" tone="warning" />
                    </div>
                    <div className="rpt-sales-summary__block">
                        <h4 className="rpt-sales-summary__block-title">Fulfilments</h4>
                        <SalesSummaryMetric label="Total" data={data.fulfilments} field="total" />
                        <SalesSummaryMetric label="Required" data={data.fulfilments} field="total_required" />
                        <SalesSummaryMetric label="Fulfilled" data={data.fulfilments} field="total_fulfilled" tone="positive" />
                    </div>
                    <div className="rpt-sales-summary__block">
                        <h4 className="rpt-sales-summary__block-title">Dispatches</h4>
                        <SalesSummaryMetric label="Total" data={data.dispatches} field="total" />
                        <SalesSummaryMetric label="Quantity" data={data.dispatches} field="total_quantity" />
                    </div>
                    <div className="rpt-sales-summary__block">
                        <h4 className="rpt-sales-summary__block-title">Returns</h4>
                        <SalesSummaryMetric label="Total" data={data.returns} field="total" />
                        <SalesSummaryMetric label="Quantity" data={data.returns} field="total_quantity" />
                        <SalesSummaryMetric label="Refund" data={data.returns} field="total_refund" tone="warning" />
                    </div>
                    <div className="rpt-sales-summary__block">
                        <h4 className="rpt-sales-summary__block-title">Customers</h4>
                        <SalesSummaryMetric label="Total" data={data.customers} field="total" />
                        <SalesSummaryMetric label="New in period" data={data.customers} field="new_in_period" />
                    </div>
                </div>
            )}
        </ReportPanel>
    );
};

export default SalesSummaryPanel;