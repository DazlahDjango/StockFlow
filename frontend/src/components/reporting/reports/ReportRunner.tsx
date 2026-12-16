// frontend/src/components/reporting/reports/ReportRunner.tsx

import { useCallback, useEffect, useMemo, useState } from "react";
import ReportRunnerHeader from "./ReportRunnerHeader";
import ReportRunnerBody from "./ReportRunnerBody";
import ReportRunnerSkeleton from "./ReportRunnerSkeleton";
import ReportErrorState from "../common/ReportErrorState";
import { useReportExecution } from "@/hooks/reporting/useReportExecution";
import { useReportDefinitions } from "@/hooks/reporting/useReportDefinitions";
import { useReportingContext } from "@/contexts/reporting";

export interface ReportRunnerProps {
    slug: string;
    reportKey: string;
    params?: Record<string, unknown>;
    autoLoad?: boolean;
    onLoadMeta?: (meta: { duration_ms?: number; label?: string; category?: string }) => void;
    className?: string;
}

const ReportRunner = ({ slug, reportKey, params, autoLoad = true, onLoadMeta, className = "" }: ReportRunnerProps) => {
    const { byKey } = useReportDefinitions();
    const { setLastReportKey } = useReportingContext();
    const definition = useMemo(() => byKey(reportKey), [byKey, reportKey]);
    const { result, resultData, meta, loading, error, run, clearError } = useReportExecution({ slug, reportKey });
    const [localError, setLocalError] = useState<string | null>(null);

    const load = useCallback(async () => {
        setLocalError(null);
        clearError();
        try {
            await run({ report_key: reportKey, params: params ?? {}, include_meta: true });
            setLastReportKey(reportKey);
        } catch (err) {
            setLocalError(err instanceof Error ? err.message : "Failed to run report.");
        }
    }, [clearError, params, reportKey, run, setLastReportKey]);

    useEffect(() => {
        if (autoLoad) load();
    }, [autoLoad, load]);

    useEffect(() => {
        if (meta && onLoadMeta) {
            onLoadMeta({ duration_ms: meta.duration_ms, label: meta.label, category: meta.category });
        }
    }, [meta, onLoadMeta]);

    const resolvedError = localError ?? error;
    const resolvedResult = resultData ?? result?.result ?? null;

    if (loading && resolvedResult === null) {
        return <ReportRunnerSkeleton className={className} />;
    }

    if (resolvedError && resolvedResult === null) {
        return <ReportErrorState message={resolvedError} onRetry={load} className={className} />;
    }

    return (
        <div className={`rpt-runner ${className}`.trim()}>
            <ReportRunnerHeader
                slug={slug}
                reportKey={reportKey}
                label={definition?.label}
                category={definition?.category}
                warehouseScope={definition?.warehouse_scope}
                loading={loading}
                onRefresh={load}
                params={params}
            />
            <ReportRunnerBody
                reportKey={reportKey}
                result={resolvedResult}
                meta={meta}
                loading={loading}
                error={resolvedError}
                onRetry={load}
            />
        </div>
    );
};

export default ReportRunner;