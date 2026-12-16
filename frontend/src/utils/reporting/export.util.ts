// frontend/src/utils/reporting/export.util.ts

import { EXPORT_FORMAT_LABELS, EXPORT_STATUS_LABELS, REPORTING_EXPORT_DEFAULT_RETENTION_DAYS } from "../../constants/api/reporting";
import type { ExportFormat, ExportStatus } from "../../constants/api/reporting";
import type { ExportJob } from "../../types/reporting";
import { formatDateTime, formatNumber, fileSizeLabel } from "./format.util";

export const formatLabel = (format: ExportFormat): string => EXPORT_FORMAT_LABELS[format] ?? format;

export const statusLabel = (status: ExportStatus): string => EXPORT_STATUS_LABELS[status] ?? status;

export const defaultRetentionDays = (): number => REPORTING_EXPORT_DEFAULT_RETENTION_DAYS;

export const exportJobSummary = (job: ExportJob): string => {
    const parts = [`${job.report_key}`, formatLabel(job.format), statusLabel(job.status)];
    if (job.row_count > 0) parts.push(`${formatNumber(job.row_count)} rows`);
    return parts.join(" · ");
};

export const canDownload = (job: ExportJob): boolean => job.status === "completed" && !!job.file_name;

export const canCancel = (job: ExportJob): boolean => job.status === "pending" || job.status === "running";

export const canDelete = (job: ExportJob): boolean => job.status !== "running";

export const isExpired = (job: ExportJob): boolean => {
    if (!job.expires_at) return false;
    return new Date(job.expires_at).getTime() <= Date.now();
};

export const exportJobDetails = (job: ExportJob): { label: string; value: string }[] => {
    const details = [
        { label: "Report", value: job.report_key },
        { label: "Format", value: formatLabel(job.format) },
        { label: "Status", value: statusLabel(job.status) },
        { label: "Rows", value: formatNumber(job.row_count) },
        { label: "File size", value: fileSizeLabel(job.file_size) },
        { label: "Created", value: formatDateTime(job.created_at) },
    ];
    if (job.completed_at) details.push({ label: "Completed", value: formatDateTime(job.completed_at) });
    if (job.expires_at) details.push({ label: "Expires", value: formatDateTime(job.expires_at) });
    return details;
};

export const suggestedFileName = (reportKey: string, format: ExportFormat): string => {
    const base = reportKey.replace(/[^A-Za-z0-9._-]+/g, "_");
    return `${base}.${format}`;
};