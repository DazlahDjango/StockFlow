// frontend/src/pages/reporting/ReportDetailPage.tsx

import { useCallback, useMemo } from "react";
import { useNavigate, useParams, useSearchParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useWarehouses } from "@/hooks/warehouse/useWarehouses";
import { useReportDefinitions } from "@/hooks/reporting/useReportDefinitions";
import { useReportingContext } from "@/contexts/reporting";
import { ReportRunner } from "@/components/reporting/reports";
import { ReportScopeBar, ReportHeader, ReportEmptyState } from "@/components/reporting/common";
import { reportingPaths } from "@/constants/routes/reporting";

const ReportDetailPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const { reportKey } = useParams<{ reportKey?: string }>();
    const [searchParams] = useSearchParams();
    const { dateRange, days } = useReportingContext();
    const { items: warehouses = [] } = useWarehouses(slug);
    const { byKey } = useReportDefinitions();
    const definition = reportKey ? byKey(reportKey) : undefined;

    const params = useMemo(() => {
        const raw: Record<string, unknown> = { days };
        searchParams.forEach((value, key) => {
            if (key !== "report_key") raw[key] = value;
        });
        return raw;
    }, [days, searchParams]);

    const handleBack = useCallback(() => navigate(reportingPaths.reports(slug)), [navigate, slug]);

    if (!reportKey) {
        return (
            <div className="rpt-report-detail-page">
                <ReportEmptyState
                    title="No report selected"
                    description="Choose a report from the catalog to view it here."
                    action={<button type="button" className="rpt-btn rpt-btn--primary" onClick={handleBack}>Browse reports</button>}
                />
            </div>
        );
    }

    return (
        <div className="rpt-report-detail-page">
            <ReportHeader
                title={definition?.label ?? reportKey}
                subtitle={definition?.description || `Report: ${reportKey}`}
                actions={
                    <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                        Back to reports
                    </button>
                }
            />
            <ReportScopeBar warehouses={warehouses} showPeriod={false} />
            <ReportRunner slug={slug} reportKey={reportKey} params={{ ...params, start_date: dateRange.start, end_date: dateRange.end }} />
        </div>
    );
};

export default ReportDetailPage;