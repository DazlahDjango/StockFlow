// frontend/src/components/catalog/products/ProductFilters.tsx

import { Search, X, LayoutGrid, List } from "lucide-react";
import type { ProductFilters as FilterType } from "@/types/catalog";

export interface ProductFiltersProps {
    filters: FilterType;
    onChange: (filters: FilterType) => void;
    onClear: () => void;
    viewMode: "grid" | "table";
    onViewChange: (mode: "grid" | "table") => void;
}

export const ProductFilters = ({ filters, onChange, onClear, viewMode, onViewChange }: ProductFiltersProps) => {
    const hasFilters = Object.keys(filters).length > 0 && (filters.search || filters.status || filters.product_type);

    return (
        <div className="cat-filters-bar">
            <div className="cat-search-wrapper">
                <Search size={16} className="cat-search-icon" />
                <input
                    type="text"
                    className="cat-input cat-search-input"
                    placeholder="Search products by name, SKU, or barcode..."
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
                    <X size={14} /> Clear
                </button>
            )}

            <div className="cat-view-toggle">
                <button className={`cat-icon-btn ${viewMode === "grid" ? "cat-bg-surface-hover" : ""}`} onClick={() => onViewChange("grid")} title="Grid View">
                    <LayoutGrid size={18} />
                </button>
                <button className={`cat-icon-btn ${viewMode === "table" ? "cat-bg-surface-hover" : ""}`} onClick={() => onViewChange("table")} title="Table View">
                    <List size={18} />
                </button>
            </div>
        </div>
    );
};

export default ProductFilters;