import React from "react";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface MfaRegenerateBackupCodesDialogProps {
    isOpen: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const MfaRegenerateBackupCodesDialog: React.FC<MfaRegenerateBackupCodesDialogProps> = ({ isOpen, onConfirm, onCancel, isLoading }) => {
    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Regenerate Backup Codes"
            message="Are you sure? This will invalidate all your old backup codes and generate new ones. You will need to save them again."
            confirmLabel="Regenerate Codes"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default MfaRegenerateBackupCodesDialog;