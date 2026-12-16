// frontend/src/hooks/reporting/useReportPolling.ts

import { useEffect, useRef } from "react";
import { EXPORT_STATUS_TERMINAL } from "@/constants/api/reporting";
import type { ExportStatus } from "@/constants/api/reporting";

export interface UseReportPollingOptions {
    jobId: number | null;
    status: ExportStatus | null;
    poll: (jobId: number | string) => Promise<void> | void;
    intervalMs?: number;
    enabled?: boolean;
}

export const useReportPolling = (options: UseReportPollingOptions): void => {
    const { jobId, status, poll, intervalMs = 2000, enabled = true } = options;
    const pollRef = useRef(poll);
    pollRef.current = poll;

    useEffect(() => {
        if (!enabled || jobId === null) return;
        if (status && (EXPORT_STATUS_TERMINAL as readonly string[]).includes(status)) return;

        let cancelled = false;
        const tick = async () => {
            if (cancelled) return;
            try {
                await pollRef.current(jobId);
            } catch {
                return;
            }
        };

        tick();
        const timer = window.setInterval(tick, intervalMs);
        return () => {
            cancelled = true;
            window.clearInterval(timer);
        };
    }, [enabled, jobId, status, intervalMs]);
};