// frontend/src/components/catalog/unitsOfMeasure/UnitOfMeasureFilters.tsx

import { Search, X } from "lucide-react";
import type { UnitOfMeasureFilters as FilterType } from "@/types/catalog";

export interface UnitOfMeasureFiltersProps {
    filters: FilterType;
    onChange: (filters: FilterType) => void;
    onClear: () => void;
}

export const UnitOfMeasureFilters = ({ filters, onChange, onClear }: UnitOfMeasureFiltersProps) => {
    const hasFilters = Object.keys(filters).length > 0 && (filters.search || filters.uom_type || filters.status);

    return (
        <div className="cat-filters-bar">
            <div className="cat-search-wrapper">
                <Search size={16} className="cat-search-icon" />
                <input
                    type="text"
                    className="cat-input cat-search-input"
                    placeholder="Search units of measure..."
                    value={filters.search || ""}
                    onChange={(e) => onChange({ ...filters, search: e.target.value })}
                />
            </div>

            <select
                className="cat-input cat-select"
                value={filters.uom_type || ""}
                onChange={(e) => onChange({ ...filters, uom_type: (e.target.value as any) || undefined })}
            >
                <option value="">All Types</option>
                <option value="count">Count</option>
                <option value="weight">Weight</option>
                <option value="volume">Volume</option>
                <option value="length">Length</option>
                <option value="area">Area</option>
                <option value="time">Time</option>
            </select>

            <select
                className="cat-input cat-select"
                value={filters.status || ""}
                onChange={(e) => onChange({ ...filters, status: (e.target.value as any) || undefined })}
            >
                <option value="">All Statuses</option>
                <option value="active">Active</option>
                <option value="draft">Draft</option>
                <option value="inactive">Inactive</option>
            </select>

            {hasFilters && (
                <button className="cat-btn-text cat-text-danger" onClick={onClear}>
                    <X size={14} /> Clear Filters
                </button>
            )}
        </div>
    );
};

export default UnitOfMeasureFilters;