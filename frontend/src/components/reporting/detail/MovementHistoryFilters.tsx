import { useMovementFilters } from "@/hooks/reporting/useReportingFilters";
import FilterChip from "../common/FilterChip";
import FilterChipGroup from "../common/FilterChipGroup";

export interface MovementHistoryFiltersProps {
    movementTypes?: string[];
    directions?: string[];
    referenceTypes?: string[];
    onApply?: (filters: Record<string, unknown>) => void;
    className?: string;
}

const MovementHistoryFilters = ({ movementTypes = [], directions = ["in", "out", "neutral"], referenceTypes = [], onApply, className = "" }: MovementHistoryFiltersProps) => {
    const { filters, setFilter, clearFilters, activeCount } = useMovementFilters();
    const handleChange = (key: string, value: string) => {
        setFilter(key as never, value as never);
        if (onApply) onApply({ ...filters, [key]: value });
    };
    return (
        <div className={`rpt-movement-filters ${className}`.trim()}>
            <div className="rpt-movement-filters__group">
                {movementTypes.length > 0 && (
                    <select className="rpt-select" value={(filters.movement_type as string) ?? ""} onChange={(e) => handleChange("movement_type", e.target.value)} aria-label="Movement type">
                        <option value="">All types</option>
                        {movementTypes.map((type) => (
                            <option key={type} value={type}>{type}</option>
                        ))}
                    </select>
                )}
                <select className="rpt-select" value={(filters.direction as string) ?? ""} onChange={(e) => handleChange("direction", e.target.value)} aria-label="Direction">
                    <option value="">Any direction</option>
                    {directions.map((dir) => (
                        <option key={dir} value={dir}>{dir}</option>
                    ))}
                </select>
                {referenceTypes.length > 0 && (
                    <select className="rpt-select" value={(filters.reference_type as string) ?? ""} onChange={(e) => handleChange("reference_type", e.target.value)} aria-label="Reference type">
                        <option value="">Any reference</option>
                        {referenceTypes.map((ref) => (
                            <option key={ref} value={ref}>{ref}</option>
                        ))}
                    </select>
                )}
                <input
                    type="number"
                    className="rpt-input"
                    placeholder="Product ID"
                    value={(filters.product_id as number | undefined) ?? ""}
                    onChange={(e) => setFilter("product_id", e.target.value ? Number(e.target.value) : undefined)}
                    aria-label="Product ID"
                />
                <input
                    type="number"
                    className="rpt-input"
                    placeholder="Warehouse ID"
                    value={(filters.warehouse_id as number | undefined) ?? ""}
                    onChange={(e) => setFilter("warehouse_id", e.target.value ? Number(e.target.value) : undefined)}
                    aria-label="Warehouse ID"
                />
            </div>
            {activeCount > 0 && (
                <FilterChipGroup label="Active filters" count={activeCount} onClear={clearFilters}>
                    {filters.movement_type && <FilterChip label={`Type: ${filters.movement_type}`} onRemove={() => setFilter("movement_type", undefined)} />}
                    {filters.direction && <FilterChip label={`Direction: ${filters.direction}`} onRemove={() => setFilter("direction", undefined)} />}
                    {filters.reference_type && <FilterChip label={`Ref: ${filters.reference_type}`} onRemove={() => setFilter("reference_type", undefined)} />}
                    {filters.product_id !== undefined && <FilterChip label={`Product: ${filters.product_id}`} onRemove={() => setFilter("product_id", undefined)} />}
                    {filters.warehouse_id !== undefined && <FilterChip label={`Warehouse: ${filters.warehouse_id}`} onRemove={() => setFilter("warehouse_id", undefined)} />}
                </FilterChipGroup>
            )}
        </div>
    );
};

export default MovementHistoryFilters;