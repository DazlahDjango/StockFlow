// frontend/src/components/suppliers/common/SupplierFiltersBar.tsx

import { LuSearch, LuX } from "react-icons/lu";
import type { SupplierFilters, SupplierStatus } from "@/types/suppliers";
import { SUPPLIER_STATUS_OPTIONS } from "@/utils/suppliers";

interface SupplierFiltersBarProps {
    filters: SupplierFilters;
    onUpdateFilters: (filters: SupplierFilters) => void;
    onResetFilters: () => void;
}

const SupplierFiltersBar = ({ filters, onUpdateFilters, onResetFilters }: SupplierFiltersBarProps) => {
    const handleSearch = (e: React.ChangeEvent<HTMLInputElement>) => {
        onUpdateFilters({ ...filters, search: e.target.value });
    };

    const toggleStatus = (status: SupplierStatus) => {
        const current = filters.status || [];
        const updated = current.includes(status)
            ? current.filter((s) => s !== status)
            : [...current, status];
        onUpdateFilters({ ...filters, status: updated });
    };

    return (
        <div className="sup-filters-bar">
            <div className="sup-input-group">
                <LuSearch className="sup-input-icon" size={16} />
                <input
                    type="text"
                    className="sup-input"
                    placeholder="Search suppliers by name, code..."
                    value={filters.search || ""}
                    onChange={handleSearch}
                />
            </div>

            <div className="sup-filter-chips">
                {SUPPLIER_STATUS_OPTIONS.map((opt) => (
                    <button
                        key={opt.value}
                        type="button"
                        className={`sup-filter-chip ${filters.status?.includes(opt.value) ? "sup-filter-chip--active" : ""}`}
                        onClick={() => toggleStatus(opt.value)}
                    >
                        {opt.label}
                    </button>
                ))}
            </div>

            {(filters.search || filters.status?.length) && (
                <button type="button" className="sup-btn sup-btn--ghost sup-btn--sm" onClick={onResetFilters}>
                    <LuX size={14} /> Clear Filters
                </button>
            )}
        </div>
    );
};

export default SupplierFiltersBar;