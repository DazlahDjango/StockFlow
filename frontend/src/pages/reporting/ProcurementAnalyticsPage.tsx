// frontend/src/pages/reporting/ProcurementAnalyticsPage.tsx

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

const ProcurementAnalyticsPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const { items: warehouses = [] } = useWarehouses(slug);
    const { days } = useReportingContext();
    const { resultData, loading, error, run, clearError } = useReportExecution({ slug, reportKey: "procurement.dashboard" });
    const [hasData, setHasData] = useState(false);

    const load = useCallback(async () => {
        clearError();
        try {
            await run({ report_key: "procurement.dashboard", params: { days }, include_meta: true });
            setHasData(true);
        } catch {
            return;
        }
    }, [clearError, days, run]);

    useEffect(() => { load(); }, [load]);

    const handleBack = useCallback(() => navigate(reportingPaths.dashboard(slug)), [navigate, slug]);

    const overview = resultData as Record<string, unknown> | null;
    const requests = (overview?.["requests"] ?? {}) as Record<string, unknown>;
    const orders = (overview?.["orders"] ?? {}) as Record<string, unknown>;
    const receipts = (overview?.["receipts"] ?? {}) as Record<string, unknown>;
    const approvals = (overview?.["approvals"] ?? {}) as Record<string, unknown>;

    return (
        <div className="rpt-procurement-analytics-page">
            <DetailReportShell
                title="Procurement analytics"
                subtitle="Pipeline, health, cycle time and bottleneck overview"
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
                    <ReportPanel title="Procurement overview" loading />
                ) : !overview ? (
                    <ReportEmptyState title="No procurement data" description="No procurement activity for the selected period." />
                ) : (
                    <div className="rpt-procurement-analytics-page__grid">
                        <ReportPanel title="Procurement overview" subtitle="Requests, orders, receipts and approvals">
                            <div className="rpt-procurement-analytics-page__stats">
                                <StatTile label="Requests" value={String(toNumber(requests["total"]))} />
                                <StatTile label="Orders" value={String(toNumber(orders["total"]))} />
                                <StatTile label="Receipts" value={String(toNumber(receipts["total"]))} />
                                <StatTile label="Approvals" value={String(toNumber(approvals["total"]))} />
                            </div>
                        </ReportPanel>
                        <ReportPanel title="Pipeline" subtitle="Requests → orders → receipts">
                            <pre className="rpt-procurement-analytics-page__raw">{JSON.stringify(overview["pipeline"] ?? {}, null, 2)}</pre>
                        </ReportPanel>
                        <ReportPanel title="Health" subtitle="Overdue orders, pending approvals and drafts">
                            <pre className="rpt-procurement-analytics-page__raw">{JSON.stringify(overview["health"] ?? {}, null, 2)}</pre>
                        </ReportPanel>
                    </div>
                )}
            </DetailReportShell>
        </div>
    );
};

export default ProcurementAnalyticsPage;