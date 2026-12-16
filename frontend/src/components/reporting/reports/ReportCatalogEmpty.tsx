// frontend/src/components/reporting/reports/ReportCatalogEmpty.tsx

import ReportEmptyState from "../common/ReportEmptyState";

export interface ReportCatalogEmptyProps {
    query?: string;
    onClear?: () => void;
    className?: string;
}

const ReportCatalogEmpty = ({ query, onClear, className = "" }: ReportCatalogEmptyProps) => (
    <ReportEmptyState
        title={query ? `No reports match "${query}"` : "No reports available"}
        description={query ? "Try a different search term or clear the search." : "The report catalog is empty."}
        action={onClear && query ? (
            <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={onClear}>
                Clear search
            </button>
        ) : undefined}
        className={className}
    />
);

export default ReportCatalogEmpty;