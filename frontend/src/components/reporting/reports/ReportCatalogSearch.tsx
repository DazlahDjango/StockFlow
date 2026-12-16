// frontend/src/components/reporting/reports/ReportCatalogSearch.tsx

import SearchInput from "../common/SearchInput";

export interface ReportCatalogSearchProps {
    value: string;
    onChange: (value: string) => void;
    resultCount?: number;
    className?: string;
}

const ReportCatalogSearch = ({ value, onChange, resultCount, className = "" }: ReportCatalogSearchProps) => (
    <div className={`rpt-catalog-search ${className}`.trim()}>
        <SearchInput value={value} onChange={onChange} placeholder="Search reports by name, key or category…" />
        {typeof resultCount === "number" && <span className="rpt-catalog-search__count">{resultCount} result{resultCount === 1 ? "" : "s"}</span>}
    </div>
);

export default ReportCatalogSearch;