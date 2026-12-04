import React from "react";
import { LuKey } from "react-icons/lu";
import type { Permission } from "@/types/accounts";
import { EmptyState } from "../common/EmptyState";
import PermissionTable from "./PermissionTable";
import PermissionFilters from "./PermissionFilters";

interface PermissionListProps {
    permissions: Permission[];
    loading: boolean;
    onRowClick: (permission: Permission) => void;
    search: string;
    onSearchChange: (val: string) => void;
    resourceFilter: string;
    onResourceFilterChange: (val: string) => void;
    availableResources: string[];
    onClearFilters: () => void;
}

const PermissionList: React.FC<PermissionListProps> = ({
    permissions,
    loading,
    onRowClick,
    search,
    onSearchChange,
    resourceFilter,
    onResourceFilterChange,
    availableResources,
    onClearFilters,
}) => {
    const hasActiveFilters = search !== "" || resourceFilter !== "";

    if (loading && permissions.length === 0) {
        return (
            <div className="acc-flex-center acc-p-8">
                <div className="acc-spinner" />
                <span className="acc-ml-2 acc-text-secondary">Loading permissions...</span>
            </div>
        );
    }

    return (
        <div className="acc-module-layout">
            <PermissionFilters
                search={search}
                onSearchChange={onSearchChange}
                resourceFilter={resourceFilter}
                onResourceFilterChange={onResourceFilterChange}
                availableResources={availableResources}
                hasActiveFilters={hasActiveFilters}
                onClearFilters={onClearFilters}
            />

            {permissions.length === 0 ? (
                <EmptyState
                    icon={<LuKey size={48} />}
                    title={hasActiveFilters ? "No permissions found" : "No permissions available"}
                    description={
                        hasActiveFilters
                            ? "Try adjusting your search or filters."
                            : "There are no permissions in the system yet."
                    }
                />
            ) : (
                <PermissionTable permissions={permissions} onRowClick={onRowClick} />
            )}
        </div>
    );
};

export default PermissionList;