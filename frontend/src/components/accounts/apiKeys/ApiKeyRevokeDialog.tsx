import React from "react";
import type { APIKey } from "@/types/accounts";
import { ConfirmDialog } from "../common/ConfirmDialog";

interface ApiKeyRevokeDialogProps {
    isOpen: boolean;
    apiKey: APIKey | null;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

const ApiKeyRevokeDialog: React.FC<ApiKeyRevokeDialogProps> = ({ isOpen, apiKey, onConfirm, onCancel, isLoading }) => {
    if (!apiKey) return null;

    return (
        <ConfirmDialog
            isOpen={isOpen}
            title="Revoke API Key"
            message={`Are you sure you want to revoke "${apiKey.name}"? Any applications using this key will immediately lose access.`}
            confirmLabel="Revoke Key"
            isDestructive={true}
            onConfirm={onConfirm}
            onCancel={onCancel}
            isLoading={isLoading}
        />
    );
};

export default ApiKeyRevokeDialog;