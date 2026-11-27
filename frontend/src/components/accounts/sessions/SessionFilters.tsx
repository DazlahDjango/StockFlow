import React from "react";
import { LuSearch, LuX } from "react-icons/lu";
import type { SessionStatus } from "@/types/accounts";

interface SessionFiltersProps {
    search: string;
    onSearchChange: (value: string) => void;
    statusFilter: SessionStatus | "";
    onStatusFilterChange: (value: SessionStatus | "") => void;
    hasActiveFilters: boolean;
    onClearFilters: () => void;
}

const SessionFilters: React.FC<SessionFiltersProps> = ({
    search,
    onSearchChange,
    statusFilter,
    onStatusFilterChange,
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
                    placeholder="Search by IP address..."
                    value={search}
                    onChange={(e) => onSearchChange(e.target.value)}
                />
            </div>

            <select
                className="acc-input acc-select"
                value={statusFilter}
                onChange={(e) => onStatusFilterChange(e.target.value as SessionStatus | "")}
            >
                <option value="">All Statuses</option>
                <option value="active">Active</option>
                <option value="revoked">Revoked</option>
                <option value="expired">Expired</option>
                <option value="logged_out">Logged Out</option>
            </select>

            {hasActiveFilters && (
                <button className="acc-btn-text acc-clear-filters" onClick={onClearFilters}>
                    <LuX size={14} /> Clear filters
                </button>
            )}
        </div>
    );
};

export default SessionFilters;