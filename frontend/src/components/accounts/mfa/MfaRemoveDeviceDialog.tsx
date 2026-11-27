import React from "react";
import type { MFADevice } from "@/types/accounts";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface MfaRemoveDeviceDialogProps {
    isOpen: boolean;
    device: MFADevice | null;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const MfaRemoveDeviceDialog: React.FC<MfaRemoveDeviceDialogProps> = ({ isOpen, device, onConfirm, onCancel, isLoading }) => {
    if (!device) return null;

    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Remove MFA Device"
            message={`Are you sure you want to remove "${device.name || device.mfa_type}"? If this is your only device, MFA will be disabled on your account.`}
            confirmLabel="Remove Device"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default MfaRemoveDeviceDialog;