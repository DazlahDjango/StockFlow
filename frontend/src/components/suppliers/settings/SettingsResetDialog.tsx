// frontend/src/components/suppliers/settings/SettingsResetDialog.tsx

import { SupplierConfirmDialog } from "../common";

interface SettingsResetDialogProps {
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const SettingsResetDialog = ({ isOpen, onClose, onConfirm, isLoading }: SettingsResetDialogProps) => {
    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Reset All Settings"
            description="Are you sure you want to reset all supplier settings to their default values? This cannot be undone."
            confirmLabel="Reset Settings"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default SettingsResetDialog;