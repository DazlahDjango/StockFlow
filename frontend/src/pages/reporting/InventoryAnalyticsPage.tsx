// frontend/src/pages/reporting/InventoryAnalyticsPage.tsx

import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useWarehouses } from "@/hooks/warehouse/useWarehouses";
import { DetailReportShell } from "@/components/reporting/detail";
import { ReportPanel, StatTile, ReportEmptyState } from "@/components/reporting/common";
import { useReportExecution } from "@/hooks/reporting/useReportExecution";
import { useReportingContext } from "@/contexts/reporting";
import { reportingPaths } from "@/constants/routes/reporting";

const toNumber = (value: unknown): number => {
    if (typeof value === "number") return Number.isFinite(value) ? value : 0;
    if (typeof value === "string") {
        const parsed = Number(value);
        return Number.isFinite(parsed) ? parsed : 0;
    }
    return 0;
};

const InventoryAnalyticsPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const { items: warehouses = [] } = useWarehouses(slug);
    const { days } = useReportingContext();
    const { resultData, loading, error, run, clearError } = useReportExecution({ slug, reportKey: "inventory.overview" });
    const [hasData, setHasData] = useState(false);

    const load = useCallback(async () => {
        clearError();
        try {
            await run({ report_key: "inventory.overview", params: { days }, include_meta: true });
            setHasData(true);
        } catch {
            return;
        }
    }, [clearError, days, run]);

    useEffect(() => { load(); }, [load]);

    const handleBack = useCallback(() => navigate(reportingPaths.dashboard(slug)), [navigate, slug]);

    const overview = resultData as Record<string, unknown> | null;
    const balances = (overview?.["balances"] ?? {}) as Record<string, unknown>;
    const movements = (overview?.["movements"] ?? {}) as Record<string, unknown>;
    const reservations = (overview?.["reservations"] ?? {}) as Record<string, unknown>;

    return (
        <div className="rpt-inventory-analytics-page">
            <DetailReportShell
                title="Inventory analytics"
                subtitle="Balances, movements, reservations and reconciliation"
                warehouses={warehouses}
                error={error && !hasData ? error : null}
                onRetry={load}
                onDismissError={clearError}
                headerActions={
                    <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                        Back to dashboard
                    </button>
                }
            >
                {loading && !hasData ? (
                    <ReportPanel title="Inventory overview" loading />
                ) : !overview ? (
                    <ReportEmptyState title="No inventory data" description="No inventory activity for the selected period." />
                ) : (
                    <div className="rpt-inventory-analytics-page__grid">
                        <ReportPanel title="Balances" subtitle="Current stock position">
                            <div className="rpt-inventory-analytics-page__stats">
                                <StatTile label="Balances" value={String(toNumber(balances["total_balances"]))} />
                                <StatTile label="With stock" value={String(toNumber(balances["with_stock"]))} tone="positive" />
                                <StatTile label="Out of stock" value={String(toNumber(balances["out_of_stock"]))} tone="negative" />
                                <StatTile label="On hand" value={String(toNumber(balances["total_on_hand"]))} />
                            </div>
                        </ReportPanel>
                        <ReportPanel title="Movements" subtitle="Inbound, outbound and neutral">
                            <div className="rpt-inventory-analytics-page__stats">
                                <StatTile label="Total movements" value={String(toNumber(movements["total"]))} />
                                <StatTile label="Inbound" value={String(toNumber(movements["inbound_count"]))} tone="positive" />
                                <StatTile label="Outbound" value={String(toNumber(movements["outbound_count"]))} tone="warning" />
                                <StatTile label="Neutral" value={String(toNumber(movements["neutral_count"]))} />
                            </div>
                        </ReportPanel>
                        <ReportPanel title="Reservations" subtitle="Active and committed reservations">
                            <div className="rpt-inventory-analytics-page__stats">
                                <StatTile label="Total" value={String(toNumber(reservations["total"]))} />
                                <StatTile label="Active" value={String(toNumber(reservations["active"]))} />
                                <StatTile label="Committed" value={String(toNumber(reservations["committed"]))} />
                                <StatTile label="Expired" value={String(toNumber(reservations["expired"]))} tone="warning" />
                            </div>
                        </ReportPanel>
                    </div>
                )}
            </DetailReportShell>
        </div>
    );
};

export default InventoryAnalyticsPage;