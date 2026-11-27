import React from "react";
import { LuX } from "react-icons/lu";
import type { APIKeyCreatePayload } from "@/types/accounts";
import ApiKeyCreateForm from "./ApiKeyCreateForm";

interface ApiKeyCreateModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSubmit: (data: APIKeyCreatePayload) => Promise<void>;
    isLoading?: boolean;
}

const ApiKeyCreateModal: React.FC<ApiKeyCreateModalProps> = ({ isOpen, onClose, onSubmit, isLoading }) => {
    if (!isOpen) return null;

    return (
        <div className="acc-modal-overlay">
            <div className="acc-modal-content">
                <div className="acc-modal-header">
                    <h3>Create API Key</h3>
                    <button className="acc-icon-btn" onClick={onClose} aria-label="Close">
                        <LuX size={20} />
                    </button>
                </div>
                <div className="acc-mfa-step">
                    <p className="acc-text-secondary mb-4">API keys allow external applications to access your account. Keep them secret.</p>
                    <ApiKeyCreateForm onSubmit={onSubmit} isLoading={isLoading} onCancel={onClose} />
                </div>
            </div>
        </div>
    );
};

export default ApiKeyCreateModal;