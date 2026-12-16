// frontend/src/utils/reporting/savedReport.util.ts

import { SAVED_REPORT_VISIBILITY_LABELS } from "../../constants/api/reporting";
import type { SavedReportVisibility } from "../../constants/api/reporting";
import type { SavedReport } from "../../types/reporting";
import { formatDateTime } from "./format.util";

export const visibilityLabel = (visibility: SavedReportVisibility): string => SAVED_REPORT_VISIBILITY_LABELS[visibility] ?? visibility;

export const isShared = (report: SavedReport): boolean => report.visibility !== "private";

export const isOwnedBy = (report: SavedReport, userId: string | number | null | undefined): boolean => {
    if (userId === null || userId === undefined) return false;
    return true;
};

export const serializeParameters = (params: Record<string, unknown> | null | undefined): Record<string, unknown> => {
    if (!params) return {};
    const out: Record<string, unknown> = {};
    Object.entries(params).forEach(([key, value]) => {
        if (value === undefined || value === null) return;
        out[key] = value;
    });
    return out;
};

export const savedReportSummary = (report: SavedReport): string => {
    const parts = [report.report_key];
    if (report.category) parts.push(report.category);
    parts.push(visibilityLabel(report.visibility));
    return parts.join(" · ");
};

export const savedReportMeta = (report: SavedReport): { label: string; value: string }[] => {
    const meta: { label: string; value: string }[] = [
        { label: "Report", value: report.report_key },
        { label: "Visibility", value: visibilityLabel(report.visibility) },
        { label: "Runs", value: String(report.run_count) },
    ];
    if (report.last_run_at) meta.push({ label: "Last run", value: formatDateTime(report.last_run_at) });
    if (report.is_default) meta.push({ label: "Default", value: "Yes" });
    return meta;
};

export const shareRoles = (report: SavedReport): string[] => report.shared_with_roles ?? [];

export const sortedSavedReports = (reports: SavedReport[]): SavedReport[] => {
    return [...reports].sort((a, b) => {
        if (a.is_default !== b.is_default) return a.is_default ? -1 : 1;
        return new Date(b.created_at).getTime() - new Date(a.created_at).getTime();
    });
};