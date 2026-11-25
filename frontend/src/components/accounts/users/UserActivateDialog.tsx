import React from "react";
import type { User } from "@/types/accounts";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface UserActivateDialogProps {
    isOpen: boolean;
    user: User | null;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const UserActivateDialog: React.FC<UserActivateDialogProps> = ({ isOpen, user, onConfirm, onCancel, isLoading }) => {
    if (!user) return null;

    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Activate User"
            message={`Are you sure you want to activate ${user.first_name} ${user.last_name}? They will regain access to the workspace.`}
            confirmLabel="Activate"
            isDestructive={false}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default UserActivateDialog;