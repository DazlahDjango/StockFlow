// frontend/src/components/reporting/reports/ReportCategoryGrid.tsx

import ReportDefinitionCard from "./ReportDefinitionCard";
import ReportEmptyState from "../common/ReportEmptyState";
import type { ReportCatalogEntry } from "@/services/reporting";

export interface ReportCategoryGridProps {
    definitions: ReportCatalogEntry[];
    onSelect?: (key: string) => void;
    emptyMessage?: string;
    className?: string;
}

const ReportCategoryGrid = ({ definitions, onSelect, emptyMessage = "No reports in this category.", className = "" }: ReportCategoryGridProps) => {
    if (!definitions || definitions.length === 0) {
        return <ReportEmptyState title="No reports" description={emptyMessage} className={className} />;
    }
    return (
        <div className={`rpt-report-grid ${className}`.trim()}>
            {definitions.map((definition) => (
                <ReportDefinitionCard key={definition.key} definition={definition} onSelect={onSelect} />
            ))}
        </div>
    );
};

export default ReportCategoryGrid;