// frontend/src/components/reporting/detail/SupplierSummaryPanel.tsx

import ReportPanel from "../common/ReportPanel";
import SupplierSummaryMetric from "./SupplierSummaryMetric";
import SupplierLifecycleTable from "./SupplierLifecycleTable";
import type { SupplierSummaryData } from "@/types/reporting";

export interface SupplierSummaryPanelProps {
    data: SupplierSummaryData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    className?: string;
}

const SupplierSummaryPanel = ({ data, loading = false, error = null, onRetry, className = "" }: SupplierSummaryPanelProps) => {
    const isEmpty = !data;
    return (
        <ReportPanel
            title="Supplier summary"
            subtitle="Suppliers, documents, quotas and lifecycle overview"
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={isEmpty && !loading}
            emptyMessage="No supplier data available."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            {data && (
                <div className="rpt-supplier-summary">
                    <div className="rpt-supplier-summary__block">
                        <h4 className="rpt-supplier-summary__block-title">Suppliers</h4>
                        <SupplierSummaryMetric label="Total" data={data.suppliers} field="total" />
                        <SupplierSummaryMetric label="Active" data={data.suppliers} field="active" tone="positive" />
                        <SupplierSummaryMetric label="Blocked" data={data.suppliers} field="blocked" tone="negative" />
                    </div>
                    <div className="rpt-supplier-summary__block">
                        <h4 className="rpt-supplier-summary__block-title">Documents</h4>
                        <SupplierSummaryMetric label="Total" data={data.documents} field="total" />
                        <SupplierSummaryMetric label="Pending" data={data.documents} field="pending" tone="warning" />
                        <SupplierSummaryMetric label="Expiring soon" data={data.documents} field="expiring_soon" tone="warning" />
                    </div>
                    <div className="rpt-supplier-summary__block">
                        <h4 className="rpt-supplier-summary__block-title">Quotas</h4>
                        <SupplierSummaryMetric label="Total" data={data.quotas} field="total" />
                        <SupplierSummaryMetric label="Exceeded" data={data.quotas} field="exceeded" tone="negative" />
                        <SupplierSummaryMetric label="Near capacity" data={data.quotas} field="near_capacity" tone="warning" />
                    </div>
                    <div className="rpt-supplier-summary__block rpt-supplier-summary__block--wide">
                        <h4 className="rpt-supplier-summary__block-title">Lifecycle events</h4>
                        <SupplierLifecycleTable rows={data.lifecycle} />
                    </div>
                </div>
            )}
        </ReportPanel>
    );
};

export default SupplierSummaryPanel;