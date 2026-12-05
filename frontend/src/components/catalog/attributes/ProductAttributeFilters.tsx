// frontend/src/components/catalog/attributes/ProductAttributeFilters.tsx

import { Search, X } from "lucide-react";
import type { ProductAttributeFilters as FilterType } from "@/types/catalog";

export interface ProductAttributeFiltersProps {
    filters: FilterType;
    onChange: (filters: FilterType) => void;
    onClear: () => void;
}

export const ProductAttributeFilters = ({ filters, onChange, onClear }: ProductAttributeFiltersProps) => {
    const hasFilters = Object.keys(filters).length > 0 && (filters.search || filters.scope || filters.status);

    return (
        <div className="cat-filters-bar">
            <div className="cat-search-wrapper">
                <Search size={16} className="cat-search-icon" />
                <input
                    type="text"
                    className="cat-input cat-search-input"
                    placeholder="Search attributes..."
                    value={filters.search || ""}
                    onChange={(e) => onChange({ ...filters, search: e.target.value })}
                />
            </div>

            <select
                className="cat-input cat-select"
                value={filters.scope || ""}
                onChange={(e) => onChange({ ...filters, scope: (e.target.value as any) || undefined })}
            >
                <option value="">All Scopes</option>
                <option value="product">Product</option>
                <option value="variant">Variant</option>
                <option value="both">Both</option>
            </select>

            <select
                className="cat-input cat-select"
                value={filters.status || ""}
                onChange={(e) => onChange({ ...filters, status: (e.target.value as any) || undefined })}
            >
                <option value="">All Statuses</option>
                <option value="active">Active</option>
                <option value="draft">Draft</option>
            </select>

            {hasFilters && (
                <button className="cat-btn-text cat-text-danger" onClick={onClear}>
                    <X size={14} /> Clear Filters
                </button>
            )}
        </div>
    );
};

export default ProductAttributeFilters;