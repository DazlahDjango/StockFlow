import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useUsers } from "@/hooks/accounts";
import { useRoles } from "@/hooks/accounts/useRoles";
import {
    UserList,
    UserCreateForm,
    UserInviteForm,
    UserDeleteDialog,
    UserActivateDialog,
    UserDeactivateDialog
} from "@/components/accounts/users";
import type { User } from "@/types/accounts";
import { toast } from "sonner";

const UsersPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const navigate = useNavigate();

    const { users, loading, listUsers, createUser, deleteUser, activateUser, deactivateUser } = useUsers();
    const { roles, listRoles } = useRoles();

    // State
    const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
    const [search, setSearch] = useState("");
    const [statusFilter, setStatusFilter] = useState<any>("");
    const [viewMode] = useState<"table" | "cards">("table");
    const [actionLoading, setActionLoading] = useState(false);

    // Modals
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [isInviteOpen, setIsInviteOpen] = useState(false);
    const [selectedUser, setSelectedUser] = useState<User | null>(null);
    const [dialogType, setDialogType] = useState<"delete" | "activate" | "deactivate" | null>(null);

    // Fetch
    useEffect(() => {
        listUsers(tenantSlug, { search, status: statusFilter || undefined });
        listRoles(tenantSlug);
    }, [tenantSlug, search, statusFilter, listUsers, listRoles]);

    // Selection
    const toggleSelectAll = (checked: boolean) => {
        if (checked) setSelectedIds(new Set(users.map(u => u.id)));
        else setSelectedIds(new Set());
    };

    const toggleSelectRow = (id: string, checked: boolean) => {
        const newSet = new Set(selectedIds);
        if (checked) newSet.add(id);
        else newSet.delete(id);
        setSelectedIds(newSet);
    };

    // Action handlers
    const handleActionClick = (user: User) => {
        setSelectedUser(user);
        // For simplicity, we show delete dialog by default on action click
        setDialogType("delete");
    };

    const handleConfirmAction = async () => {
        if (!selectedUser || !dialogType) return;
        setActionLoading(true);
        try {
            if (dialogType === "delete") await deleteUser(tenantSlug, selectedUser.id);
            if (dialogType === "activate") await activateUser(tenantSlug, selectedUser.id);
            if (dialogType === "deactivate") await deactivateUser(tenantSlug, selectedUser.id);
            toast.success("Action completed successfully.");
            setDialogType(null);
            setSelectedUser(null);
        } catch (err) {
            toast.error("Action failed.");
        } finally {
            setActionLoading(false);
        }
    };

    const handleCreate = async (data: any) => {
        await createUser(tenantSlug, data);
        toast.success("User created.");
        setIsCreateOpen(false);
    };

    const handleInvite = async (data: any) => {
        // Assuming you have an invite hook or service
        toast.success("Invitation sent.");
        setIsInviteOpen(false);
    };

    // Bulk actions
    const handleBulkActivate = async () => {
        for (const id of selectedIds) await activateUser(tenantSlug, id);
        toast.success("Users activated.");
        setSelectedIds(new Set());
    };

    const handleBulkDeactivate = async () => {
        for (const id of selectedIds) await deactivateUser(tenantSlug, id);
        toast.success("Users deactivated.");
        setSelectedIds(new Set());
    };

    const handleBulkDelete = async () => {
        for (const id of selectedIds) await deleteUser(tenantSlug, id);
        toast.success("Users deleted.");
        setSelectedIds(new Set());
    };

    return (
        <div className="acc-page-container">
            <div className="acc-page-header">
                <div>
                    <h1 className="acc-page-title">Users</h1>
                    <p className="acc-page-subtitle">Manage users, roles, and access to your workspace.</p>
                </div>
                <div className="acc-page-actions">
                    <button className="acc-btn-secondary" onClick={() => setIsInviteOpen(true)}>Invite User</button>
                    <button className="acc-btn-primary" onClick={() => setIsCreateOpen(true)}>Add User</button>
                </div>
            </div>

            <UserList
                users={users}
                loading={loading}
                selectedIds={selectedIds}
                onSelectAll={toggleSelectAll}
                onSelectRow={toggleSelectRow}
                onRowClick={(user) => navigate(`/t/${tenantSlug}/accounts/users/${user.id}`)}
                onActionClick={handleActionClick}
                onBulkActivate={handleBulkActivate}
                onBulkDeactivate={handleBulkDeactivate}
                onBulkDelete={handleBulkDelete}
                onClearSelection={() => setSelectedIds(new Set())}
                search={search}
                onSearchChange={setSearch}
                statusFilter={statusFilter}
                onStatusFilterChange={setStatusFilter}
                onClearFilters={() => { setSearch(""); setStatusFilter(""); }}
                onCreateClick={() => setIsCreateOpen(true)}
            />

            {/* Modals */}
            {isCreateOpen && (
                <div className="acc-modal-overlay">
                    <div className="acc-modal-content">
                        <UserCreateForm onSubmit={handleCreate} isLoading={actionLoading} onCancel={() => setIsCreateOpen(false)} />
                    </div>
                </div>
            )}

            {isInviteOpen && (
                <div className="acc-modal-overlay">
                    <div className="acc-modal-content">
                        <UserInviteForm onSubmit={handleInvite} isLoading={actionLoading} onCancel={() => setIsInviteOpen(false)} roles={roles} />
                    </div>
                </div>
            )}

            <UserDeleteDialog isOpen={dialogType === "delete"} user={selectedUser} onConfirm={handleConfirmAction} onCancel={() => setDialogType(null)} isLoading={actionLoading} />
            <UserActivateDialog isOpen={dialogType === "activate"} user={selectedUser} onConfirm={handleConfirmAction} onCancel={() => setDialogType(null)} isLoading={actionLoading} />
            <UserDeactivateDialog isOpen={dialogType === "deactivate"} user={selectedUser} onConfirm={handleConfirmAction} onCancel={() => setDialogType(null)} isLoading={actionLoading} />
        </div>
    );
};

export default UsersPage;