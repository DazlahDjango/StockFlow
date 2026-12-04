import React from "react";
import { LuX } from "react-icons/lu";
import type { RoleCreatePayload, Permission } from "@/types/accounts";
import RoleEditForm from "./RoleEditForm";

interface RoleCreateModalProps {
    isOpen: boolean;
    permissions: Permission[];
    onClose: () => void;
    onSubmit: (data: RoleCreatePayload) => Promise<void>;
    isLoading?: boolean;
}

const RoleCreateModal: React.FC<RoleCreateModalProps> = ({ isOpen, permissions, onClose, onSubmit, isLoading }) => {
    if (!isOpen) return null;

    return (
        <div className="acc-modal-overlay">
            <div className="acc-modal-content acc-modal-lg">
                <div className="acc-modal-header">
                    <h3>Create Custom Role</h3>
                    <button className="acc-icon-btn" onClick={onClose} aria-label="Close">
                        <LuX size={20} />
                    </button>
                </div>
                <div className="acc-mfa-step">
                    <RoleEditForm permissions={permissions} onSubmit={onSubmit} isLoading={isLoading} onCancel={onClose} />
                </div>
            </div>
        </div>
    );
};

export default RoleCreateModal;