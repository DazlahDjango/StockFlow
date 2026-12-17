// frontend/src/pages/reporting/DashboardPage.tsx

import { useCallback, useMemo } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useReportingContext } from "@/contexts/reporting";
import { useDashboard } from "@/hooks/reporting/useDashboard";
import { useWarehouses } from "@/hooks/warehouse/useWarehouses";
import { useNavigate } from "react-router-dom";
import { DashboardHeader } from "@/components/reporting/dashboard";
import { KpiStrip } from "@/components/reporting/dashboard";
import { InventoryOverviewPanel } from "@/components/reporting/dashboard";
import { StockByLocationPanel } from "@/components/reporting/dashboard";
import { StockByCategoryPanel } from "@/components/reporting/dashboard";
import { LowStockAlertPanel } from "@/components/reporting/dashboard";
import { TopMovingProductsPanel } from "@/components/reporting/dashboard";
import { PurchaseOrderSummaryPanel } from "@/components/reporting/dashboard";
import { StockSummaryPanel } from "@/components/reporting/dashboard";
import { RecentActivityPanel } from "@/components/reporting/dashboard";
import { QuickActionsPanel } from "@/components/reporting/dashboard";
import { AutomationCard } from "@/components/reporting/dashboard";
import { DashboardSkeleton } from "@/components/reporting/dashboard";
import { ReportErrorState } from "@/components/reporting/common";
import { reportingPaths } from "@/constants/routes/reporting";

const DashboardPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const { days } = useReportingContext();
    const { items: warehouses = [] } = useWarehouses(slug);
    const dashboardParams = useMemo(() => ({ days }), [days]);
    const {
        composite,
        compositeLoading,
        compositeError,
        refresh,
        clearError,
    } = useDashboard({ slug, params: dashboardParams });

    const loading = compositeLoading && composite === null;
    const error = compositeError && composite === null ? compositeError : null;

    const handleRefresh = useCallback(() => {
        clearError();
        refresh();
    }, [clearError, refresh]);

    const navigateTo = useCallback((path: string) => navigate(path), [navigate]);

    const panelData = useMemo(() => composite, [composite]);

    if (loading && !panelData) {
        return (
            <div className="rpt-dashboard-page">
                <DashboardHeader warehouses={warehouses} loading />
                <DashboardSkeleton />
            </div>
        );
    }

    if (error && !panelData) {
        return (
            <div className="rpt-dashboard-page">
                <DashboardHeader warehouses={warehouses} />
                <ReportErrorState title="Unable to load dashboard" message={error} onRetry={handleRefresh} />
            </div>
        );
    }

    return (
        <div className="rpt-dashboard-page">
            <DashboardHeader warehouses={warehouses} loading={compositeLoading} />
            {panelData && (
                <>
                    <KpiStrip
                        data={panelData.kpi}
                        loading={compositeLoading}
                        onCardClick={(label) => {
                            if (label === "Low stock") navigateTo(reportingPaths.movements(slug));
                            if (label === "Pending POs") navigateTo(reportingPaths.reports(slug));
                            if (label === "Stockouts") navigateTo(reportingPaths.movements(slug));
                        }}
                    />
                    <div className="rpt-dashboard-row rpt-dashboard-row--analytics">
                        <InventoryOverviewPanel
                            data={panelData.inventory_overview}
                            loading={compositeLoading}
                            error={compositeError}
                            onRetry={handleRefresh}
                        />
                        <StockByLocationPanel
                            data={panelData.stock_by_location}
                            loading={compositeLoading}
                            error={compositeError}
                            onRetry={handleRefresh}
                            onRowClick={(warehouseId) => navigateTo(`${reportingPaths.movements(slug)}?warehouse_id=${warehouseId}`)}
                        />
                    </div>
                    <div className="rpt-dashboard-row rpt-dashboard-row--operational">
                        <LowStockAlertPanel
                            data={panelData.low_stock}
                            loading={compositeLoading}
                            error={compositeError}
                            onRetry={handleRefresh}
                            onViewAll={() => navigateTo(reportingPaths.movements(slug))}
                            onRowClick={(productId) => navigateTo(`${reportingPaths.movements(slug)}?product_id=${productId}`)}
                        />
                        <TopMovingProductsPanel
                            data={panelData.top_moving}
                            loading={compositeLoading}
                            error={compositeError}
                            onRetry={handleRefresh}
                            onViewReport={() => navigateTo(reportingPaths.movements(slug))}
                            onRowClick={(productId) => navigateTo(`${reportingPaths.movements(slug)}?product_id=${productId ?? ""}`)}
                        />
                        <PurchaseOrderSummaryPanel
                            data={panelData.purchase_order_summary}
                            loading={compositeLoading}
                            error={compositeError}
                            onRetry={handleRefresh}
                            onStatusClick={(status) => navigateTo(`${reportingPaths.reports(slug)}?report_key=procurement.orders.list&status=${status}`)}
                            onViewAll={() => navigateTo(`${reportingPaths.reports(slug)}?report_key=procurement.orders.list`)}
                        />
                        <QuickActionsPanel
                            onAddProduct={() => navigateTo("/catalog/products/new")}
                            onCreatePurchaseOrder={() => navigateTo("/procurement/purchase-orders/new")}
                            onStockTransfer={() => navigateTo("/inventory/transfers/new")}
                            onAddWarehouse={() => navigateTo("/warehouse/warehouses/new")}
                            onGenerateReport={() => navigateTo(reportingPaths.reports(slug))}
                        />
                    </div>
                    <div className="rpt-dashboard-row rpt-dashboard-row--summary">
                        <StockSummaryPanel
                            data={panelData.stock_summary}
                            loading={compositeLoading}
                            error={compositeError}
                            onRetry={handleRefresh}
                        />
                        <StockByCategoryPanel
                            data={panelData.stock_by_category}
                            loading={compositeLoading}
                            error={compositeError}
                            onRetry={handleRefresh}
                            onCategoryClick={(categoryId) => navigateTo(`${reportingPaths.reports(slug)}?category=${categoryId ?? ""}`)}
                        />
                        <RecentActivityPanel
                            data={panelData.recent_activity}
                            loading={compositeLoading}
                            error={compositeError}
                            onRetry={handleRefresh}
                            onViewAll={() => navigateTo(reportingPaths.activity(slug))}
                        />
                        <AutomationCard
                            available={false}
                            unavailableReason="Automation is available on upgraded plans."
                        />
                    </div>
                </>
            )}
        </div>
    );
};

export default DashboardPage;