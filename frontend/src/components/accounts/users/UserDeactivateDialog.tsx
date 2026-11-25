import React from "react";
import type { User } from "@/types/accounts";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface UserDeactivateDialogProps {
    isOpen: boolean;
    user: User | null;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const UserDeactivateDialog: React.FC<UserDeactivateDialogProps> = ({ isOpen, user, onConfirm, onCancel, isLoading }) => {
    if (!user) return null;

    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Deactivate User"
            message={`Are you sure you want to deactivate ${user.first_name} ${user.last_name}? They will be immediately logged out of all sessions.`}
            confirmLabel="Deactivate"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default UserDeactivateDialog;