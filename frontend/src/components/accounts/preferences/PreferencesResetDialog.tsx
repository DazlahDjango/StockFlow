import React from "react";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface PreferencesResetDialogProps {
    isOpen: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const PreferencesResetDialog: React.FC<PreferencesResetDialogProps> = ({ isOpen, onConfirm, onCancel, isLoading }) => {
    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Reset Preferences"
            message="Are you sure you want to reset all your preferences to their default values? This action cannot be undone."
            confirmLabel="Reset to Defaults"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default PreferencesResetDialog;