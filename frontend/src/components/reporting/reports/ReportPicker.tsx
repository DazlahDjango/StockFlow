// frontend/src/components/reporting/reports/ReportPicker.tsx

import { useMemo, useState } from "react";
import ReportCategoryTabs from "./ReportCategoryTabs";
import ReportCategoryGrid from "./ReportCategoryGrid";
import ReportCatalogSearch from "./ReportCatalogSearch";
import ReportCatalogEmpty from "./ReportCatalogEmpty";
import { useReportDefinitions } from "@/hooks/reporting/useReportDefinitions";

export interface ReportPickerProps {
    onSelect?: (key: string) => void;
    initialCategory?: string;
    className?: string;
}

const ReportPicker = ({ onSelect, initialCategory, className = "" }: ReportPickerProps) => {
    const { all, categories, categoryCounts, defaultCategory } = useReportDefinitions();
    const [category, setCategory] = useState<string>(initialCategory ?? defaultCategory);
    const [query, setQuery] = useState("");

    const visible = useMemo(() => {
        const normalized = query.trim().toLowerCase();
        if (normalized) {
            return all.filter((entry) =>
                entry.key.toLowerCase().includes(normalized) ||
                entry.label.toLowerCase().includes(normalized) ||
                entry.category.toLowerCase().includes(normalized)
            );
        }
        return all.filter((entry) => entry.category === category);
    }, [all, category, query]);

    const isSearching = query.trim().length > 0;

    return (
        <div className={`rpt-report-picker ${className}`.trim()}>
            <ReportCatalogSearch value={query} onChange={setQuery} resultCount={isSearching ? visible.length : undefined} />
            {!isSearching && (
                <ReportCategoryTabs
                    categories={categories}
                    active={category}
                    counts={categoryCounts}
                    onChange={(next) => { setCategory(next); setQuery(""); }}
                />
            )}
            {visible.length === 0 ? (
                <ReportCatalogEmpty query={isSearching ? query : undefined} onClear={() => setQuery("")} />
            ) : (
                <ReportCategoryGrid definitions={visible} onSelect={onSelect} />
            )}
        </div>
    );
};

export default ReportPicker;