import React from "react";
import { LuCheck, LuCopy, LuCircleAlert } from "react-icons/lu";
import { CopyButton } from "../common/CopyButton";
import type { APIKeyCreateResponse } from "@/types/accounts";

interface ApiKeyCreatedDialogProps {
    isOpen: boolean;
    keyData: APIKeyCreateResponse | null;
    onClose: () => void;
}

const ApiKeyCreatedDialog: React.FC<ApiKeyCreatedDialogProps> = ({ isOpen, keyData, onClose }) => {
    if (!isOpen || !keyData) return null;

    return (
        <div className="acc-modal-overlay">
            <div className="acc-modal-content">
                <div className="acc-modal-header">
                    <h3 className="acc-text-success flex items-center gap-2">
                        <LuCheck size={20} /> API Key Generated
                    </h3>
                </div>

                <div className="acc-mfa-step">
                    <div className="acc-backup-warning">
                        <LuCircleAlert size={20} className="acc-text-warning shrink-0" />
                        <p>Please copy this key now. For security reasons, <strong>you will not be able to see it again.</strong></p>
                    </div>

                    <div className="acc-auth-secret-box acc-mt-4">
                        <code className="break-all">{keyData.api_key}</code>
                    </div>

                    <div className="acc-form-actions">
                        <CopyButton text={keyData.api_key} label="Copy to clipboard" />
                        <button className="acc-btn-primary" onClick={onClose}>
                            I've copied my key
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ApiKeyCreatedDialog;