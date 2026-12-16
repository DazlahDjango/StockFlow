// frontend/src/pages/reporting/SupplierAnalyticsPage.tsx

import { useCallback, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useWarehouses } from "@/hooks/warehouse/useWarehouses";
import { DetailReportShell, SupplierSummaryPanel, SupplierPerformancePanel } from "@/components/reporting/detail";
import { useDetailReports } from "@/hooks/reporting/useDetailReports";
import { useReportingContext } from "@/contexts/reporting";
import { reportingPaths } from "@/constants/routes/reporting";

const SupplierAnalyticsPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const { items: warehouses = [] } = useWarehouses(slug);
    const { days } = useReportingContext();
    const {
        supplierSummary,
        supplierSummaryLoading,
        supplierSummaryError,
        loadSupplierSummary,
        clearErrors,
    } = useDetailReports();

    const load = useCallback(() => {
        clearErrors();
        loadSupplierSummary(slug, { days });
    }, [clearErrors, days, loadSupplierSummary, slug]);

    useEffect(() => { load(); }, [load]);

    const handleBack = useCallback(() => navigate(reportingPaths.dashboard(slug)), [navigate, slug]);

    return (
        <div className="rpt-supplier-analytics-page">
            <DetailReportShell
                title="Supplier analytics"
                subtitle="Supplier directory, documents, quotas and performance"
                warehouses={warehouses}
                headerActions={
                    <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                        Back to dashboard
                    </button>
                }
            >
                <SupplierSummaryPanel
                    data={supplierSummary}
                    loading={supplierSummaryLoading}
                    error={supplierSummaryError}
                    onRetry={load}
                />
                <SupplierPerformancePanel slug={slug} warehouses={warehouses} />
            </DetailReportShell>
        </div>
    );
};

export default SupplierAnalyticsPage;