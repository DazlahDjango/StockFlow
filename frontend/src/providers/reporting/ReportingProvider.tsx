// frontend/src/providers/reporting/ReportingProvider.tsx

import { useCallback, useEffect, useMemo } from "react";
import { Outlet } from "react-router-dom";
import { ReportingContextProvider } from "@/contexts/reporting";
import { useTenantSlug } from "@/hooks/tenants";
import { useDashboardDateRange } from "@/hooks/reporting/useDashboardDateRange";
import { useWarehouseScope } from "@/hooks/reporting/useWarehouseScope";
import { useReportDefinitions } from "@/hooks/reporting/useReportDefinitions";
import { REPORTING_STORAGE_KEYS } from "@/constants/api/reporting";
import type { ReactNode } from "react";

export interface ReportingProviderProps {
    children?: ReactNode;
}

const readLastReportKey = (): string | null => {
    try {
        const raw = localStorage.getItem(REPORTING_STORAGE_KEYS.lastReportKey);
        if (!raw) return null;
        const parsed = JSON.parse(raw) as unknown;
        return typeof parsed === "string" && parsed.length > 0 ? parsed : null;
    } catch {
        return null;
    }
};

const writeLastReportKey = (key: string | null): void => {
    try {
        if (key === null) localStorage.removeItem(REPORTING_STORAGE_KEYS.lastReportKey);
        else localStorage.setItem(REPORTING_STORAGE_KEYS.lastReportKey, JSON.stringify(key));
    } catch {
        return;
    }
};

export const ReportingProvider = ({ children }: ReportingProviderProps) => {
    const slug = useTenantSlug();
    const { range, label, days, setRange, setStart, setEnd, resetRange } = useDashboardDateRange();
    const { warehouseIds, isAllLocations, warehouseHeader, setWarehouseIds, addWarehouse, removeWarehouse, clearWarehouses } = useWarehouseScope();
    const { all, categories, warehouseScoped, defaultCategory } = useReportDefinitions();

    const lastReportKey = useMemo(() => readLastReportKey(), []);

    const setLastReportKey = useCallback((key: string | null) => {
        writeLastReportKey(key);
    }, []);

    const contextValue = useMemo(
        () => ({
            slug: slug ?? "",
            tenantSlug: slug ?? "",
            dateRange: range,
            dateRangeLabel: label,
            days,
            warehouseIds,
            warehouseHeader,
            isAllLocations,
            setDateRange: setRange,
            setStart,
            setEnd,
            resetDateRange: resetRange,
            setWarehouseIds,
            addWarehouse,
            removeWarehouse,
            clearWarehouses,
            reportDefinitions: all,
            reportCategories: categories,
            defaultCategory,
            warehouseScopedReports: warehouseScoped,
            lastReportKey,
            setLastReportKey,
        }),
        [slug, range, label, days, warehouseIds, warehouseHeader, isAllLocations, setRange, setStart, setEnd, resetRange, setWarehouseIds, addWarehouse, removeWarehouse, clearWarehouses, all, categories, defaultCategory, warehouseScoped, lastReportKey, setLastReportKey]
    );

    useEffect(() => {
        if (!slug) return;
        return () => {
            writeLastReportKey(null);
        };
    }, [slug]);

    return (
        <ReportingContextProvider value={contextValue}>
            {children || <Outlet />}
        </ReportingContextProvider>
    );
};