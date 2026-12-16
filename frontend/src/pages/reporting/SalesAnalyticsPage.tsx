// frontend/src/pages/reporting/SalesAnalyticsPage.tsx

import { useCallback, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useWarehouses } from "@/hooks/warehouse/useWarehouses";
import { DetailReportShell, SalesSummaryPanel, SalesPipelinePanel } from "@/components/reporting/detail";
import { useDetailReports } from "@/hooks/reporting/useDetailReports";
import { useReportingContext } from "@/contexts/reporting";
import { reportingPaths } from "@/constants/routes/reporting";

const SalesAnalyticsPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const { items: warehouses = [] } = useWarehouses(slug);
    const { days } = useReportingContext();
    const {
        salesSummary,
        salesSummaryLoading,
        salesSummaryError,
        salesPipeline,
        salesPipelineLoading,
        salesPipelineError,
        loadSalesSummary,
        loadSalesPipeline,
        clearErrors,
    } = useDetailReports();

    const load = useCallback(() => {
        clearErrors();
        loadSalesSummary(slug, { days });
        loadSalesPipeline(slug, { days });
    }, [clearErrors, days, loadSalesPipeline, loadSalesSummary, slug]);

    useEffect(() => { load(); }, [load]);

    const handleBack = useCallback(() => navigate(reportingPaths.dashboard(slug)), [navigate, slug]);

    return (
        <div className="rpt-sales-analytics-page">
            <DetailReportShell
                title="Sales analytics"
                subtitle="Orders, fulfilment, dispatch, returns and customers"
                warehouses={warehouses}
                headerActions={
                    <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                        Back to dashboard
                    </button>
                }
            >
                <SalesSummaryPanel
                    data={salesSummary}
                    loading={salesSummaryLoading}
                    error={salesSummaryError}
                    onRetry={load}
                />
                <SalesPipelinePanel
                    data={salesPipeline}
                    loading={salesPipelineLoading}
                    error={salesPipelineError}
                    onRetry={load}
                />
            </DetailReportShell>
        </div>
    );
};

export default SalesAnalyticsPage;