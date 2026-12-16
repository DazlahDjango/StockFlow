// frontend/src/contexts/reporting/ReportingContext.tsx

import { createContext, useContext } from "react";
import type { ReactNode } from "react";
import type { ReportCatalogEntry } from "@/services/reporting";
import type { DateRange } from "@/utils/reporting";

export interface ReportingContextValue {
    slug: string;
    tenantSlug: string;
    dateRange: DateRange;
    dateRangeLabel: string;
    days: number;
    warehouseIds: number[];
    warehouseHeader: string | undefined;
    isAllLocations: boolean;
    setDateRange: (range: DateRange) => void;
    setStart: (value: string) => void;
    setEnd: (value: string) => void;
    resetDateRange: (days?: number) => void;
    setWarehouseIds: (ids: number[]) => void;
    addWarehouse: (id: number) => void;
    removeWarehouse: (id: number) => void;
    clearWarehouses: () => void;
    reportDefinitions: ReportCatalogEntry[];
    reportCategories: string[];
    defaultCategory: string;
    warehouseScopedReports: ReportCatalogEntry[];
    lastReportKey: string | null;
    setLastReportKey: (key: string | null) => void;
}

export const ReportingContext = createContext<ReportingContextValue | undefined>(undefined);

export interface ReportingContextProviderProps {
    value: ReportingContextValue;
    children?: ReactNode;
}

export const ReportingContextProvider = ({ value, children }: ReportingContextProviderProps) => (
    <ReportingContext.Provider value={value}>{children}</ReportingContext.Provider>
);

export const useReportingContext = (): ReportingContextValue => {
    const context = useContext(ReportingContext);
    if (!context) {
        throw new Error("useReportingContext must be used within a ReportingProvider.");
    }
    return context;
};