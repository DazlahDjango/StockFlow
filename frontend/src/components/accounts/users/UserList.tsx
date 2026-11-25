import React from "react";
import { LuUsers } from "react-icons/lu";
import type { User } from "@/types/accounts";
import { EmptyState } from "../common/EmptyState";
import UserFilters from "./UserFilters";
import UserBulkActions from "./UserBulkActions";
import UserTable from "./UserTable";

interface UserListProps {
    users: User[];
    loading: boolean;
    selectedIds: Set<string>;
    onSelectAll: (checked: boolean) => void;
    onSelectRow: (id: string, checked: boolean) => void;
    onRowClick: (user: User) => void;
    onActionClick: (user: User) => void;
    onBulkActivate: () => void;
    onBulkDeactivate: () => void;
    onBulkDelete: () => void;
    onClearSelection: () => void;
    search: string;
    onSearchChange: (val: string) => void;
    statusFilter: any;
    onStatusFilterChange: (val: any) => void;
    onClearFilters: () => void;
    onCreateClick: () => void;
}

const UserList: React.FC<UserListProps> = ({
    users, loading, selectedIds, onSelectAll, onSelectRow, onRowClick, onActionClick,
    onBulkActivate, onBulkDeactivate, onBulkDelete, onClearSelection,
    search, onSearchChange, statusFilter, onStatusFilterChange, onClearFilters, onCreateClick
}) => {

    const hasActiveFilters = search !== "" || statusFilter !== "";

    if (loading && users.length === 0) {
        return (
            <div className="acc-flex-center acc-p-8">
                <div className="acc-spinner" />
                <span className="acc-ml-2 acc-text-secondary">Loading users...</span>
            </div>
        );
    }

    return (
        <div className="acc-module-layout">
            <UserFilters
                search={search}
                onSearchChange={onSearchChange}
                statusFilter={statusFilter}
                onStatusFilterChange={onStatusFilterChange}
                hasActiveFilters={hasActiveFilters}
                onClearFilters={onClearFilters}
            />

            <UserBulkActions
                selectedCount={selectedIds.size}
                onActivate={onBulkActivate}
                onDeactivate={onBulkDeactivate}
                onDelete={onBulkDelete}
                onClear={onClearSelection}
            />

            {users.length === 0 ? (
                <EmptyState
                    icon={<LuUsers size={48} />}
                    title={hasActiveFilters ? "No users match your filters" : "No users found"}
                    description={hasActiveFilters ? "Try adjusting your search or filters." : "Get started by creating a new user."}
                    action={
                        !hasActiveFilters && (
                            <button className="acc-btn-primary" onClick={onCreateClick}>
                                Add User
                            </button>
                        )
                    }
                />
            ) : (
                <UserTable
                    users={users}
                    selectedIds={selectedIds}
                    onSelectAll={onSelectAll}
                    onSelectRow={onSelectRow}
                    onRowClick={onRowClick}
                    onActionClick={onActionClick}
                />
            )}
        </div>
    );
};

export default UserList;