import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { useRoles } from "@/hooks/accounts";
import { usePermissions } from "@/hooks/accounts";
import { RoleList, RoleCreateModal, RoleDeleteDialog } from "@/components/accounts/roles";
import type { Role } from "@/types/accounts";
import { toast } from "sonner";

const RolesPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const { roles, loading, submitting, listRoles, createRole, deleteRole } = useRoles();
    const { permissions, listPermissions } = usePermissions();

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [roleToDelete, setRoleToDelete] = useState<Role | null>(null);
    const [isDeleting, setIsDeleting] = useState(false);

    useEffect(() => {
        listRoles(tenantSlug);
        listPermissions(tenantSlug);
    }, [tenantSlug, listRoles, listPermissions]);

    const handleCreate = async (data: any) => {
        try {
            await createRole(tenantSlug, data);
            toast.success("Role created successfully.");
            setIsCreateOpen(false);
        } catch (err) {
            toast.error("Failed to create role.");
        }
    };

    const handleDelete = async () => {
        if (!roleToDelete) return;
        setIsDeleting(true);
        try {
            await deleteRole(tenantSlug, roleToDelete.id);
            toast.success("Role deleted.");
            setRoleToDelete(null);
        } catch (err) {
            toast.error("Failed to delete role.");
        } finally {
            setIsDeleting(false);
        }
    };

    return (
        <div className="acc-page-container">
            <div className="acc-page-header">
                <div>
                    <h1 className="acc-page-title">Roles & Permissions</h1>
                    <p className="acc-page-subtitle">Manage custom roles and their associated permissions.</p>
                </div>
                <button className="acc-btn-primary" onClick={() => setIsCreateOpen(true)}>
                    Create Custom Role
                </button>
            </div>

            <RoleList
                roles={roles}
                loading={loading}
                onEditClick={(_role) => { /* Navigate to edit page or open modal */ }}
                onDeleteClick={(role) => setRoleToDelete(role)}
                onCreateClick={() => setIsCreateOpen(true)}
            />

            <RoleCreateModal
                isOpen={isCreateOpen}
                permissions={permissions}
                onClose={() => setIsCreateOpen(false)}
                onSubmit={handleCreate}
                isLoading={submitting}
            />

            <RoleDeleteDialog
                isOpen={!!roleToDelete}
                role={roleToDelete}
                onConfirm={handleDelete}
                onCancel={() => setRoleToDelete(null)}
                isLoading={isDeleting}
            />
        </div>
    );
};

export default RolesPage;