// frontend/src/hooks/reporting/useReportDefinitions.ts

import { useCallback, useMemo } from "react";
import { metadataService, type ReportCatalogEntry } from "@/services/reporting";
import { REPORT_CATEGORIES } from "@/constants/api/reporting";

export interface UseReportDefinitionsResult {
    all: ReportCatalogEntry[];
    categories: string[];
    byCategory: (category: string) => ReportCatalogEntry[];
    byKey: (key: string) => ReportCatalogEntry | undefined;
    search: (term: string) => ReportCatalogEntry[];
    warehouseScoped: ReportCatalogEntry[];
    categoryCounts: Record<string, number>;
    defaultCategory: string;
}

export const useReportDefinitions = (): UseReportDefinitionsResult => {
    const all = useMemo(() => metadataService.listDefinitions(), []);
    const categories = useMemo(() => metadataService.categories(), []);
    const warehouseScoped = useMemo(() => all.filter((entry) => entry.warehouse_scope), [all]);

    const byCategory = useCallback((category: string) => metadataService.listDefinitions(category), []);
    const byKey = useCallback((key: string) => metadataService.getDefinition(key), []);

    const search = useCallback(
        (term: string) => {
            const normalized = term.trim().toLowerCase();
            if (!normalized) return all;
            return all.filter(
                (entry) =>
                    entry.key.toLowerCase().includes(normalized) ||
                    entry.label.toLowerCase().includes(normalized) ||
                    entry.category.toLowerCase().includes(normalized)
            );
        },
        [all]
    );

    const categoryCounts = useMemo(() => {
        const counts: Record<string, number> = {};
        for (const entry of all) {
            counts[entry.category] = (counts[entry.category] ?? 0) + 1;
        }
        return counts;
    }, [all]);

    const defaultCategory = useMemo(
        () => (REPORT_CATEGORIES[0] ? String(REPORT_CATEGORIES[0]) : categories[0] ?? ""),
        [categories]
    );

    return { all, categories, byCategory, byKey, search, warehouseScoped, categoryCounts, defaultCategory };
};

export type { ReportCatalogEntry };