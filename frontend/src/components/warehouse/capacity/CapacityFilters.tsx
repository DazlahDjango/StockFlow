import { Search, Filter } from "lucide-react";
import type { CapacityListParams } from "@/services/warehouse/capacity.service";

interface CapacityFiltersProps {
    filters: CapacityListParams;
    onChange: (filters: CapacityListParams) => void;
}

export const CapacityFilters = ({ filters, onChange }: CapacityFiltersProps) => {
    return (
        <div className="war-filters">
            <div className="war-search-wrap">
                <Search size={16} className="war-search-icon" />
                <input className="war-input war-search-input" placeholder="Search by location ID..." value={filters.location || ""} onChange={(e) => onChange({ ...filters, location: e.target.value })} />
            </div>
            <div className="war-filter-group">
                <Filter size={16} className="war-text-muted" />
                <select className="war-select" value={filters.unit || ""} onChange={(e) => onChange({ ...filters, unit: e.target.value || undefined })}>
                    <option value="">All Units</option>
                    <option value="unit">Units</option>
                    <option value="volume">Volume</option>
                    <option value="weight">Weight</option>
                    <option value="pallet">Pallets</option>
                </select>
            </div>
        </div>
    );
};

export default CapacityFilters;