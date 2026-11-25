import React from "react";
import { LuSearch, LuX } from "react-icons/lu";
import type { UserListParams, UserStatus } from "@/types/accounts";

interface UserFiltersProps {
    search: string;
    onSearchChange: (value: string) => void;
    statusFilter: UserStatus | "";
    onStatusFilterChange: (value: UserStatus | "") => void;
    hasActiveFilters: boolean;
    onClearFilters: () => void;
}

const UserFilters: React.FC<UserFiltersProps> = ({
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
                    placeholder="Search users by name, email, or username..."
                    value={search}
                    onChange={(e) => onSearchChange(e.target.value)}
                />
            </div>

            <select
                className="acc-input acc-select"
                value={statusFilter}
                onChange={(e) => onStatusFilterChange(e.target.value as UserStatus | "")}
            >
                <option value="">All Statuses</option>
                <option value="active">Active</option>
                <option value="pending">Pending</option>
                <option value="inactive">Inactive</option>
                <option value="suspended">Suspended</option>
                <option value="locked">Locked</option>
            </select>

            {hasActiveFilters && (
                <button className="acc-btn-text acc-clear-filters" onClick={onClearFilters}>
                    <LuX size={14} /> Clear filters
                </button>
            )}
        </div>
    );
};

export default UserFilters;