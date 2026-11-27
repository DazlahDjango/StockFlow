import React from "react";
import type { Session } from "@/types/accounts";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface SessionRevokeDialogProps {
    isOpen: boolean;
    session: Session | null;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const SessionRevokeDialog: React.FC<SessionRevokeDialogProps> = ({ isOpen, session, onConfirm, onCancel, isLoading }) => {
    if (!session) return null;

    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Revoke Session"
            message={`Are you sure you want to revoke the session for "${session.device_name || 'this device'}"? They will be immediately logged out.`}
            confirmLabel="Revoke"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default SessionRevokeDialog;