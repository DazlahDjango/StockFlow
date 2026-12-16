// frontend/src/hooks/reporting/useDashboardDateRange.ts

import { useCallback, useEffect, useMemo, useState } from "react";
import { REPORTING_DEFAULT_DAYS, REPORTING_STORAGE_KEYS } from "@/constants/api/reporting";
import { defaultDateRange, rangeLabel, validateDateRange, type DateRange } from "@/utils/reporting";

const readStoredRange = (): DateRange | null => {
    try {
        const raw = localStorage.getItem(REPORTING_STORAGE_KEYS.dateRange);
        if (!raw) return null;
        const parsed = JSON.parse(raw) as Partial<DateRange>;
        if (typeof parsed.start !== "string" || typeof parsed.end !== "string") return null;
        return { start: parsed.start, end: parsed.end };
    } catch {
        return null;
    }
};

const writeStoredRange = (range: DateRange): void => {
    try {
        localStorage.setItem(REPORTING_STORAGE_KEYS.dateRange, JSON.stringify(range));
    } catch {
        return;
    }
};

export interface UseDashboardDateRangeResult {
    range: DateRange;
    label: string;
    days: number;
    setRange: (next: DateRange) => void;
    setStart: (value: string) => void;
    setEnd: (value: string) => void;
    resetRange: (days?: number) => void;
}

export const useDashboardDateRange = (initialDays = REPORTING_DEFAULT_DAYS): UseDashboardDateRangeResult => {
    const [range, setRangeState] = useState<DateRange>(() => readStoredRange() ?? defaultDateRange(initialDays));

    const persist = useCallback((next: DateRange) => {
        const validated = validateDateRange(next);
        setRangeState(validated);
        writeStoredRange(validated);
    }, []);

    const setRange = useCallback((next: DateRange) => persist(next), [persist]);

    const setStart = useCallback(
        (value: string) => persist({ start: value, end: range.end }),
        [persist, range.end]
    );

    const setEnd = useCallback(
        (value: string) => persist({ start: range.start, end: value }),
        [persist, range.start]
    );

    const resetRange = useCallback(
        (days = initialDays) => persist(defaultDateRange(days)),
        [persist, initialDays]
    );

    useEffect(() => {
        const validated = validateDateRange(range);
        if (validated.start !== range.start || validated.end !== range.end) {
            persist(validated);
        }
    }, [range, persist]);

    const days = useMemo(() => {
        const start = new Date(range.start);
        const end = new Date(range.end);
        return Math.floor((end.getTime() - start.getTime()) / (24 * 60 * 60 * 1000)) + 1;
    }, [range]);

    const label = useMemo(() => rangeLabel(range), [range]);

    return { range, label, days, setRange, setStart, setEnd, resetRange };
};