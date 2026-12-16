// frontend/src/components/reporting/detail/SupplierPerformancePanel.tsx

import { useCallback, useEffect } from "react";
import ReportPanel from "../common/ReportPanel";
import SupplierLeadTimeTable from "./SupplierLeadTimeTable";
import SupplierPerformanceTable from "./SupplierPerformanceTable";
import SupplierPerformanceFilters from "./SupplierPerformanceFilters";
import ReportScopeBar from "../common/ReportScopeBar";
import ExportButton from "../common/ExportButton";
import { useDetailReports } from "@/hooks/reporting/useDetailReports";
import type { Warehouse } from "@/types/warehouse";

export interface SupplierPerformancePanelProps {
    slug: string;
    warehouses?: Warehouse[];
    className?: string;
}

const SupplierPerformancePanel = ({ slug, warehouses = [], className = "" }: SupplierPerformancePanelProps) => {
    const { supplierPerformance, supplierPerformanceLoading, supplierPerformanceError, loadSupplierPerformance } = useDetailReports();

    const load = useCallback((filters?: Record<string, unknown>) => {
        loadSupplierPerformance(slug, filters as never);
    }, [loadSupplierPerformance, slug]);

    useEffect(() => { load(); }, [load]);

    return (
        <div className={`rpt-supplier-performance-panel ${className}`.trim()}>
            <ReportScopeBar warehouses={warehouses} showPeriod={false} showDateRange={false} />
            <ReportPanel
                title="Supplier performance"
                subtitle="Lead times, fulfilment rates and reference data"
                actions={<ExportButton slug={slug} reportKey="procurement.orders.summary" />}
                loading={supplierPerformanceLoading}
                error={supplierPerformanceError}
                onRetry={() => load()}
                empty={!supplierPerformance && !supplierPerformanceLoading}
                emptyMessage="No supplier performance data."
            >
                <SupplierPerformanceFilters onApply={(filters) => load(filters)} />
                {supplierPerformance && (
                    <div className="rpt-supplier-performance-panel__grid">
                        <div className="rpt-supplier-performance-panel__block">
                            <h4 className="rpt-movement-chart__title">Lead time</h4>
                            <SupplierLeadTimeTable rows={supplierPerformance.lead_time} />
                        </div>
                        <div className="rpt-supplier-performance-panel__block">
                            <h4 className="rpt-movement-chart__title">Performance</h4>
                            <SupplierPerformanceTable rows={supplierPerformance.performance} />
                        </div>
                    </div>
                )}
            </ReportPanel>
        </div>
    );
};

export default SupplierPerformancePanel;