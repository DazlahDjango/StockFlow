// frontend/src/pages/reporting/SavedReportDetailPage.tsx

import { useCallback, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSavedReports } from "@/hooks/reporting/useSavedReports";
import { useReportExecution } from "@/hooks/reporting/useReportExecution";
import { ReportRunner } from "@/components/reporting/reports";
import { ReportHeader, ReportErrorState, ReportEmptyState, ReportPanel } from "@/components/reporting/common";
import { SavedReportVisibilityBadge, SavedReportDefaultBadge, SavedReportRunButton } from "@/components/reporting/savedReports";
import { formatDateTime } from "@/utils/reporting";

const SavedReportDetailPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const { savedReportId } = useParams<{ savedReportId: string }>();
    const {
        current,
        currentLoading,
        currentError,
        loadOne,
        run,
        runLoading,
    } = useSavedReports({ slug });
    const { resultData, run: runReport } = useReportExecution({ slug, reportKey: current?.report_key });

    const loadReport = useCallback(() => {
        if (savedReportId) loadOne(savedReportId);
    }, [loadOne, savedReportId]);

    useEffect(() => { loadReport(); }, [loadReport]);

    const handleRun = useCallback(async () => {
        if (!current) return;
        try {
            await run(current.id);
            await runReport({ report_key: current.report_key, params: (current.parameters ?? {}) as Record<string, unknown>, include_meta: true });
        } catch {
            return;
        }
    }, [current, run, runReport]);

    const handleBack = useCallback(() => navigate("/reporting/saved-reports"), [navigate]);

    if (currentLoading && !current) {
        return (
            <div className="rpt-saved-report-detail-page">
                <ReportPanel title="Loading saved report…" loading />
            </div>
        );
    }

    if (currentError && !current) {
        return (
            <div className="rpt-saved-report-detail-page">
                <ReportErrorState title="Saved report unavailable" message={currentError} onRetry={loadReport} />
            </div>
        );
    }

    if (!current) {
        return (
            <div className="rpt-saved-report-detail-page">
                <ReportEmptyState
                    title="Saved report not found"
                    description="This saved report may have been deleted."
                    action={<button type="button" className="rpt-btn rpt-btn--primary" onClick={handleBack}>Back to saved reports</button>}
                />
            </div>
        );
    }

    return (
        <div className="rpt-saved-report-detail-page">
            <ReportHeader
                title={current.name}
                subtitle={current.description || `Saved report: ${current.report_key}`}
                badge={
                    <div className="rpt-saved-report-detail-page__badges">
                        {current.is_default && <SavedReportDefaultBadge />}
                        <SavedReportVisibilityBadge visibility={current.visibility} />
                    </div>
                }
                actions={
                    <div className="rpt-saved-report-detail-page__actions">
                        <SavedReportRunButton onClick={handleRun} loading={runLoading} />
                        <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                            Back to saved reports
                        </button>
                    </div>
                }
            />
            <div className="rpt-saved-report-detail-page__meta">
                <span>Runs: {current.run_count}</span>
                {current.last_run_at && <span>Last run: {formatDateTime(current.last_run_at)}</span>}
            </div>
            <ReportRunner slug={slug} reportKey={current.report_key} params={(current.parameters ?? {}) as Record<string, unknown>} autoLoad={Boolean(resultData)} />
        </div>
    );
};

export default SavedReportDetailPage;