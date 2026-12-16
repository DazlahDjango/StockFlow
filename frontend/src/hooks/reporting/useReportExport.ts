// frontend/src/hooks/reporting/useReportExport.ts — patch (fix ExportFormat import)

import { useCallback, useState } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { createExportJob, selectExportCreateError, selectExportCreateLoading } from "@/store/reporting";
import type { ExportFormat } from "@/constants/api/reporting";
import type { ExportJob } from "@/types/reporting";

export interface UseReportExportOptions {
    slug: string;
}

export interface UseReportExportResult {
    creating: boolean;
    error: string | null;
    lastJob: ExportJob | null;
    exportNow: (reportKey: string, format: ExportFormat, params?: Record<string, unknown>) => Promise<ExportJob>;
    quickExport: (reportKey: string, format: ExportFormat, params?: Record<string, unknown>) => Promise<void>;
}

export const useReportExport = (options: UseReportExportOptions): UseReportExportResult => {
    const { slug } = options;
    const dispatch = useAppDispatch();
    const creating = useAppSelector(selectExportCreateLoading);
    const error = useAppSelector(selectExportCreateError);
    const [lastJob, setLastJob] = useState<ExportJob | null>(null);

    const exportNow = useCallback(
        async (reportKey: string, format: ExportFormat, params?: Record<string, unknown>): Promise<ExportJob> => {
            const action = await dispatch(createExportJob({ slug, payload: { report_key: reportKey, format, params } }));
            if (createExportJob.fulfilled.match(action)) {
                setLastJob(action.payload);
                return action.payload;
            }
            throw new Error(typeof action.payload === "string" ? action.payload : "Failed to create export.");
        },
        [dispatch, slug]
    );

    const quickExport = useCallback(
        async (reportKey: string, format: ExportFormat, params?: Record<string, unknown>): Promise<void> => {
            try {
                await exportNow(reportKey, format, params);
            } catch {
                return;
            }
        },
        [exportNow]
    );

    return { creating, error, lastJob, exportNow, quickExport };
};