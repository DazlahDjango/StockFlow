// frontend/src/components/suppliers/suppliers/SupplierFilters.tsx

import type { SupplierFilters as ISupplierFilters, SupplierStatus } from "@/types/suppliers";
import { SUPPLIER_STATUS_OPTIONS } from "@/utils/suppliers";
import { LuSearch, LuX, LuFilter } from "react-icons/lu";

interface SupplierFiltersProps {
    filters: ISupplierFilters;
    onUpdateFilters: (filters: ISupplierFilters) => void;
    onResetFilters: () => void;
}

const SupplierFilters = ({ filters, onUpdateFilters, onResetFilters }: SupplierFiltersProps) => {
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
        <div className="sup-filters">
            <div className="sup-filters__search">
                <LuSearch className="sup-input-icon" size={16} />
                <input
                    type="text"
                    className="sup-input"
                    placeholder="Search by name, code, or email..."
                    value={filters.search || ""}
                    onChange={handleSearch}
                />
            </div>

            <div className="sup-filters__dropdown">
                <button type="button" className="sup-btn sup-btn--secondary">
                    <LuFilter size={16} /> Status
                </button>
                <div className="sup-filters__menu">
                    {SUPPLIER_STATUS_OPTIONS.map((opt) => (
                        <label key={opt.value} className="sup-checkbox">
                            <input
                                type="checkbox"
                                checked={filters.status?.includes(opt.value) || false}
                                onChange={() => toggleStatus(opt.value)}
                            />
                            <span>{opt.label}</span>
                        </label>
                    ))}
                </div>
            </div>

            {(filters.search || filters.status?.length || filters.risk_level?.length) && (
                <button type="button" className="sup-btn sup-btn--ghost" onClick={onResetFilters}>
                    <LuX size={14} /> Clear
                </button>
            )}
        </div>
    );
};

export default SupplierFilters;