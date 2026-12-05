// frontend/src/components/catalog/categories/CategoryFilters.tsx

import { Search, X } from "lucide-react";
import type { CategoryFilters as FilterType } from "@/types/catalog";

export interface CategoryFiltersProps {
    filters: FilterType;
    onChange: (filters: FilterType) => void;
    onClear: () => void;
}

export const CategoryFilters = ({ filters, onChange, onClear }: CategoryFiltersProps) => {
    const hasFilters = Object.keys(filters).length > 0 && (filters.search || filters.status);

    return (
        <div className="cat-filters-bar">
            <div className="cat-search-wrapper">
                <Search size={16} className="cat-search-icon" />
                <input
                    type="text"
                    className="cat-input cat-search-input"
                    placeholder="Search categories..."
                    value={filters.search || ""}
                    onChange={(e) => onChange({ ...filters, search: e.target.value })}
                />
            </div>

            <select
                className="cat-input cat-select"
                value={filters.status || ""}
                onChange={(e) => onChange({ ...filters, status: (e.target.value as any) || undefined })}
            >
                <option value="">All Statuses</option>
                <option value="active">Active</option>
                <option value="draft">Draft</option>
                <option value="inactive">Inactive</option>
                <option value="archived">Archived</option>
            </select>

            {hasFilters && (
                <button className="cat-btn-text cat-text-danger" onClick={onClear}>
                    <X size={14} /> Clear Filters
                </button>
            )}
        </div>
    );
};

export default CategoryFilters;