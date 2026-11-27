import React from "react";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface SessionRevokeAllDialogProps {
    isOpen: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const SessionRevokeAllDialog: React.FC<SessionRevokeAllDialogProps> = ({ isOpen, onConfirm, onCancel, isLoading }) => {
    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Log out all other devices"
            message="Are you sure you want to log out of all other devices? Your current session will remain active. This is recommended if you suspect unauthorized access."
            confirmLabel="Log out all devices"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default SessionRevokeAllDialog;