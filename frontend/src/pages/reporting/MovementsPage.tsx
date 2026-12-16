// frontend/src/pages/reporting/MovementsPage.tsx

import { useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useWarehouses } from "@/hooks/warehouse/useWarehouses";
import { DetailReportShell, MovementHistoryPanel, MovementSummaryPanel } from "@/components/reporting/detail";
import { useDetailReports } from "@/hooks/reporting/useDetailReports";
import { reportingPaths } from "@/constants/routes/reporting";
import type { MovementHistoryRow } from "@/types/reporting";

const MovementsPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const { items: warehouses = [] } = useWarehouses(slug);
    const { movementsSummary, movementsSummaryLoading, movementsSummaryError, loadMovementsSummary, clearErrors } = useDetailReports();

    const handleViewReport = useCallback(() => {
        navigate(`${reportingPaths.reports(slug)}?report_key=inventory.movements.list`);
    }, [navigate, slug]);

    const handleBack = useCallback(() => navigate(reportingPaths.dashboard(slug)), [navigate, slug]);

    const handleRowClick = useCallback((row: MovementHistoryRow) => {
        navigate(`/t/${slug}/inventory/movements/${row.id}`);
    }, [navigate, slug]);

    const handleRefreshSummary = useCallback(() => {
        clearErrors();
        loadMovementsSummary(slug, { days: 30 });
    }, [clearErrors, loadMovementsSummary, slug]);

    return (
        <div className="rpt-movements-page">
            <DetailReportShell
                title="Stock movements"
                subtitle="Track stock in, stock out, transfers and adjustments"
                warehouses={warehouses}
                headerActions={
                    <div className="rpt-movements-page__actions">
                        <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleViewReport}>
                            Open in reports
                        </button>
                        <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                            Back to dashboard
                        </button>
                    </div>
                }
            >
                <MovementHistoryPanel
                    slug={slug}
                    warehouses={warehouses}
                    movementTypes={["purchase_receipt", "sale_dispatch", "transfer_in", "transfer_out", "adjustment", "return", "count"]}
                    referenceTypes={["purchase_order", "sales_order", "transfer", "adjustment", "return", "stock_count"]}
                    onRowClick={handleRowClick}
                />
                <MovementSummaryPanel
                    data={movementsSummary}
                    loading={movementsSummaryLoading}
                    error={movementsSummaryError}
                    onRetry={handleRefreshSummary}
                />
            </DetailReportShell>
        </div>
    );
};

export default MovementsPage;