// frontend/src/components/reporting/detail/SupplierPerformanceFilters.tsx

import { useSupplierPerformanceFilters } from "@/hooks/reporting/useReportingFilters";

export interface SupplierPerformanceFiltersProps {
    onApply?: (filters: Record<string, unknown>) => void;
    className?: string;
}

const SupplierPerformanceFilters = ({ onApply, className = "" }: SupplierPerformanceFiltersProps) => {
    const { filters, setFilter } = useSupplierPerformanceFilters();
    const handleChange = (key: string, value: number | undefined) => {
        setFilter(key as never, value as never);
        if (onApply) onApply({ ...filters, [key]: value });
    };
    return (
        <div className={`rpt-supplier-performance-filters ${className}`.trim()}>
            <label className="rpt-field">
                <span className="rpt-field__label">Days</span>
                <input
                    type="number"
                    className="rpt-input"
                    min={1}
                    value={filters.days ?? 90}
                    onChange={(e) => handleChange("days", e.target.value ? Number(e.target.value) : undefined)}
                />
            </label>
            <label className="rpt-field">
                <span className="rpt-field__label">Limit</span>
                <input
                    type="number"
                    className="rpt-input"
                    min={1}
                    value={filters.limit ?? 10}
                    onChange={(e) => handleChange("limit", e.target.value ? Number(e.target.value) : undefined)}
                />
            </label>
        </div>
    );
};

export default SupplierPerformanceFilters;