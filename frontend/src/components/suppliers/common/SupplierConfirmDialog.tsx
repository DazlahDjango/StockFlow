// frontend/src/components/suppliers/common/SupplierConfirmDialog.tsx

import type { ReactNode } from "react";

interface SupplierConfirmDialogProps {
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    title: string;
    description: string | ReactNode;
    confirmLabel?: string;
    cancelLabel?: string;
    isDestructive?: boolean;
    isLoading?: boolean;
}

const SupplierConfirmDialog = ({
    isOpen,
    onClose,
    onConfirm,
    title,
    description,
    confirmLabel = "Confirm",
    cancelLabel = "Cancel",
    isDestructive = false,
    isLoading = false
}: SupplierConfirmDialogProps) => {
    if (!isOpen) return null;

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog">
                <h3 className="sup-dialog__title">{title}</h3>
                <div className="sup-dialog__desc">{description}</div>
                <div className="sup-dialog__actions">
                    <button
                        type="button"
                        className="sup-btn sup-btn--secondary"
                        onClick={onClose}
                        disabled={isLoading}
                    >
                        {cancelLabel}
                    </button>
                    <button
                        type="button"
                        className={`sup-btn ${isDestructive ? "sup-btn--danger" : "sup-btn--primary"}`}
                        onClick={onConfirm}
                        disabled={isLoading}
                    >
                        {isLoading ? "Processing..." : confirmLabel}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default SupplierConfirmDialog;