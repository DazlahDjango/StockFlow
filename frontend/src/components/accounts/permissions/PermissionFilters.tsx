import React from "react";
import { LuSearch, LuX } from "react-icons/lu";

interface PermissionFiltersProps {
    search: string;
    onSearchChange: (value: string) => void;
    resourceFilter: string;
    onResourceFilterChange: (value: string) => void;
    availableResources: string[];
    hasActiveFilters: boolean;
    onClearFilters: () => void;
}

const PermissionFilters: React.FC<PermissionFiltersProps> = ({
    search,
    onSearchChange,
    resourceFilter,
    onResourceFilterChange,
    availableResources,
    hasActiveFilters,
    onClearFilters,
}) => {
    return (
        <div className="acc-filters-bar">
            <div className="acc-search-input-wrapper">
                <LuSearch className="acc-search-icon" size={18} />
                <input
                    type="text"
                    className="acc-input acc-pl-10"
                    placeholder="Search permissions by name or code..."
                    value={search}
                    onChange={(e) => onSearchChange(e.target.value)}
                />
            </div>

            <select
                className="acc-input acc-select"
                value={resourceFilter}
                onChange={(e) => onResourceFilterChange(e.target.value)}
            >
                <option value="">All Resources</option>
                {availableResources.map((res) => (
                    <option key={res} value={res}>
                        {res.charAt(0).toUpperCase() + res.slice(1).replace(/_/g, " ")}
                    </option>
                ))}
            </select>

            {hasActiveFilters && (
                <button className="acc-btn-text acc-clear-filters" onClick={onClearFilters}>
                    <LuX size={14} /> Clear filters
                </button>
            )}
        </div>
    );
};

export default PermissionFilters;