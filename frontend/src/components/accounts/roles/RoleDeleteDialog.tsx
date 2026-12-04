import React from "react";
import type { Role } from "@/types/accounts";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface RoleDeleteDialogProps {
    isOpen: boolean;
    role: Role | null;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const RoleDeleteDialog: React.FC<RoleDeleteDialogProps> = ({ isOpen, role, onConfirm, onCancel, isLoading }) => {
    if (!role) return null;

    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Delete Role"
            message={`Are you sure you want to delete the "${role.name}" role? Users with this role will lose these permissions immediately.`}
            confirmLabel="Delete Role"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default RoleDeleteDialog;