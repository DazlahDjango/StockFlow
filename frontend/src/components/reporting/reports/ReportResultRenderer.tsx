// frontend/src/components/reporting/reports/ReportResultRenderer.tsx

import { useMemo } from "react";
import GenericResultTable from "./GenericResultTable";
import GenericResultSummary from "./GenericResultSummary";
import ReportEmptyState from "../common/ReportEmptyState";

export interface ReportResultRendererProps {
    reportKey: string;
    result: unknown;
    className?: string;
}

const extractRows = (result: unknown): Array<Record<string, unknown>> | null => {
    if (Array.isArray(result)) {
        return result.filter((item): item is Record<string, unknown> => typeof item === "object" && item !== null);
    }
    if (result && typeof result === "object") {
        const candidate = result as Record<string, unknown>;
        for (const key of ["rows", "items", "results", "data"]) {
            const value = candidate[key];
            if (Array.isArray(value)) {
                return value.filter((item): item is Record<string, unknown> => typeof item === "object" && item !== null);
            }
        }
    }
    return null;
};

const isSummaryObject = (result: unknown): result is Record<string, unknown> => {
    return Boolean(result) && typeof result === "object" && !Array.isArray(result);
};

const ReportResultRenderer = ({ reportKey, result, className = "" }: ReportResultRendererProps) => {
    const rows = useMemo(() => extractRows(result), [result]);

    if (rows !== null) {
        if (rows.length === 0) return <ReportEmptyState title="Empty report" description="No rows were returned for this report." className={className} />;
        return <GenericResultTable rows={rows} className={className} />;
    }

    if (isSummaryObject(result)) {
        return <GenericResultSummary data={result} excludeKeys={["meta", "report_key"]} className={className} />;
    }

    if (result === null || result === undefined) {
        return <ReportEmptyState title="No data" description={`Report "${reportKey}" returned no data.`} className={className} />;
    }

    return <p className={`rpt-generic-summary__scalar ${className}`.trim()}>{String(result)}</p>;
};

export default ReportResultRenderer;