import React from "react";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface AvatarRemoveDialogProps {
    isOpen: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const AvatarRemoveDialog: React.FC<AvatarRemoveDialogProps> = ({ isOpen, onConfirm, onCancel, isLoading }) => {
    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Remove Avatar"
            message="Are you sure you want to remove your profile picture? This action cannot be undone."
            confirmLabel="Remove"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default AvatarRemoveDialog;