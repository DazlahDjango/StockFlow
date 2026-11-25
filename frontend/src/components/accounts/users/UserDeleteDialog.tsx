import React from "react";
import type { User } from "@/types/accounts";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface UserDeleteDialogProps {
    isOpen: boolean;
    user: User | null;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const UserDeleteDialog: React.FC<UserDeleteDialogProps> = ({ isOpen, user, onConfirm, onCancel, isLoading }) => {
    if (!user) return null;

    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Delete User"
            message={`Are you sure you want to permanently delete ${user.first_name} ${user.last_name}? This action cannot be undone.`}
            confirmLabel="Delete User"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default UserDeleteDialog;